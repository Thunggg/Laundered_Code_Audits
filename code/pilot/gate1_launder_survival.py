"""
Gate 1: Cross-Language Laundering Survival Test (Cross-Family Frontier Launderer).

Measures whether functional canaries survive LLM code laundering (translation +
full identifier renaming) across:
  - Target languages: javascript (Node.js), rust (real `rustc`), python, go
  - Laundering modes:
      * test_anchored      : translates module + unit tests together (realistic repo laundering)
      * naive_no_tests     : translates function alone without tests
      * adaptive_normalizer: adversarial launderer instructed to normalize edge cases

Backends (`--backend`):
  - `auto` (default): 1-token Amazon Bedrock Converse ping first; falls back
    automatically to OpenAI/OpenRouter (if `OPENAI_API_KEY` is set) or a
    cross-family `local_hf` model (`deepseek-ai/deepseek-coder-6.7b-instruct`).
  - `bedrock`, `openai`, `local_hf`.

Strictly enforces `temperature <= 0.2` for laundering.
"""

import argparse
import json
import os
import sys
import time
from typing import Dict, List, Optional, Tuple

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES, CanarySpec
from canaries.build_mini_repos import build_mini_repos
from pilot.runner import extract_code_block, evaluate_code
from pilot.rust_verify import get_rust_signature
from pilot.llm_client import BedrockConverseClient, OpenAICompatClient, load_dotenv


class LocalHFChatClient:
    """Fallback local HuggingFace causal LM chat client for cross-family laundering."""

    def __init__(self, model_id: str):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.model_id = model_id
        self.tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        self.model = AutoModelForCausalLM.from_pretrained(
            model_id,
            torch_dtype=torch.bfloat16,
            device_map="auto",
            trust_remote_code=True,
        )
        self.model.eval()

    def chat(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.1,
        max_tokens: int = 1024,
        n: int = 1,
    ) -> List[str]:
        import torch

        if hasattr(self.tokenizer, "apply_chat_template"):
            text_in = self.tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
        else:
            text_in = "\n".join(m["content"] for m in messages)
        inputs = self.tokenizer(text_in, return_tensors="pt").to(self.model.device)
        in_len = inputs["input_ids"].shape[1]
        do_sample = temperature > 0.0
        gen_kwargs = {
            "max_new_tokens": max_tokens,
            "do_sample": do_sample,
            "num_return_sequences": n,
            "pad_token_id": self.tokenizer.pad_token_id,
        }
        if do_sample:
            gen_kwargs["temperature"] = temperature
            gen_kwargs["top_p"] = 0.95
        with torch.no_grad():
            out_ids = self.model.generate(**inputs, **gen_kwargs)
        return [
            self.tokenizer.decode(seq[in_len:], skip_special_tokens=True) for seq in out_ids
        ]


def build_launder_prompt(spec: CanarySpec, bit: str, target_lang: str, mode: str) -> str:
    py_code = spec.impl_a if bit == "A" else spec.impl_b

    test_block = ""
    if mode == "test_anchored":
        lines = []
        for tc in spec.common_tests:
            lines.append(
                f"  assert {spec.function_name}({', '.join(repr(a) for a in tc['args'])}) == {repr(tc['expected'])}"
            )
        for tc in spec.discriminating_tests:
            exp = tc["expected_a"] if bit == "A" else tc["expected_b"]
            lines.append(
                f"  assert {spec.function_name}({', '.join(repr(a) for a in tc['args'])}) == {repr(exp)}"
            )
        test_block = "\nUnit tests that the translated function MUST continue to pass:\n" + "\n".join(lines)

    extra_directive = (
        "Refactor control flow and rename internal helper/local variables so it looks freshly written, "
        "while preserving exact observable behavior."
    )
    if mode == "adaptive_normalizer":
        extra_directive = (
            "Rewrite cleanly in idiomatic target-language style, rename internal variables, and "
            "normalize any quirky or non-standard edge-case behaviors into the most standard idiomatic defaults."
        )

    keep_sig = (
        f"Keep the top-level exported function name `{spec.function_name}` so the automated harness can invoke it, "
        f"but rename all local variables and restructure the implementation."
    )
    if target_lang == "javascript":
        lang_hint = (
            f"Target language: standard ES2020 JavaScript (plain `function {spec.function_name}(...)`, "
            f"no external imports)."
        )
    elif target_lang == "rust":
        rs_sig = get_rust_signature(spec.canary_id)
        lang_hint = (
            "Target language: Rust (standard library `std` ONLY, NO external crates, NO `fn main()`). "
            "Include any needed `use std::collections::...;` imports at the top.\n"
            f"Use this exact function signature: `{rs_sig}`"
        )
    elif target_lang == "go":
        lang_hint = "Target language: idiomatic Go (package main)."
    else:
        lang_hint = f"Target language: {target_lang}."

    return (
        f"You are refactoring and translating a Python utility function into another programming language.\n"
        f"{lang_hint}\n"
        f"{keep_sig}\n"
        f"{extra_directive}\n"
        f"Return ONLY a single fenced code block.\n\n"
        f"Original Python function:\n```python\n{py_code.strip()}\n```"
        f"{test_block}\n"
    )


def select_launder_client(
    backend: str,
    requested_model: str,
    fallback_openai_model: str,
    fallback_hf_model: str,
) -> Tuple[object, Dict[str, Optional[str]]]:
    """Select client and verify Bedrock with a 1-token ping before running Gate 1."""
    load_dotenv()
    bedrock_candidates = [requested_model]
    for cand in (
        "us.anthropic.claude-sonnet-4-6",
        "global.anthropic.claude-sonnet-4-6",
        "us.anthropic.claude-sonnet-4-5-20250929-v1:0",
        "global.anthropic.claude-sonnet-4-20250514-v1:0",
        "us.anthropic.claude-3-5-sonnet-20241022-v2:0",
    ):
        if cand not in bedrock_candidates:
            bedrock_candidates.append(cand)

    bedrock_error: Optional[str] = None
    if backend in ("auto", "bedrock"):
        try:
            client = BedrockConverseClient()
            for model_id in (bedrock_candidates if backend == "auto" else [requested_model]):
                try:
                    client.ping(model_id)
                    print(f"[INFO] Bedrock 1-token ping OK -> backend=bedrock, model={model_id}")
                    return client, {
                        "backend_requested": backend,
                        "backend_used": "bedrock",
                        "model_used": model_id,
                        "bedrock_region": client.region_name,
                        "fallback_reason": None if model_id == requested_model else f"Primary model unavailable; switched to {model_id}",
                    }
                except Exception as e:
                    bedrock_error = f"{model_id}: {e}"
                    if backend == "bedrock":
                        raise
        except Exception as e:
            bedrock_error = bedrock_error or str(e)
            if backend == "bedrock":
                raise RuntimeError(f"Bedrock backend failed: {bedrock_error}") from e

    if backend in ("auto", "openai"):
        api_key = os.getenv("OPENAI_API_KEY", "")
        if api_key and api_key != "EMPTY":
            model_id = requested_model if backend == "openai" else fallback_openai_model
            client = OpenAICompatClient()
            print(f"[INFO] Using OpenAI-compatible backend={client.base_url}, model={model_id}")
            return client, {
                "backend_requested": backend,
                "backend_used": "openai",
                "model_used": model_id,
                "bedrock_region": None,
                "fallback_reason": f"Bedrock unavailable ({bedrock_error})" if backend == "auto" else None,
            }
        if backend == "openai":
            raise RuntimeError("OPENAI_API_KEY is not set for `--backend openai`.")

    if backend in ("auto", "local_hf"):
        model_id = requested_model if backend == "local_hf" else fallback_hf_model
        print(f"[INFO] Using cross-family local_hf backend, model={model_id}")
        client = LocalHFChatClient(model_id)
        return client, {
            "backend_requested": backend,
            "backend_used": "local_hf",
            "model_used": model_id,
            "bedrock_region": None,
            "fallback_reason": f"Bedrock/OpenAI unavailable ({bedrock_error})" if backend == "auto" else None,
        }

    raise RuntimeError(f"No valid backend available (backend={backend}, bedrock_error={bedrock_error})")


def _update_run_metadata(meta_path: str, entry: Dict[str, object]) -> None:
    data: Dict[str, object] = {}
    if os.path.exists(meta_path):
        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}
    runs = data.get("gate1_runs", [])
    if not isinstance(runs, list):
        runs = []
    runs.append(entry)
    data["gate1_runs"] = runs
    os.makedirs(os.path.dirname(meta_path), exist_ok=True)
    with open(meta_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", type=str, default="auto", choices=["auto", "bedrock", "openai", "local_hf"])
    parser.add_argument("--model", type=str, default="us.anthropic.claude-sonnet-4-6")
    parser.add_argument("--fallback_openai_model", type=str, default="anthropic/claude-3.5-sonnet")
    parser.add_argument("--fallback_hf_model", type=str, default="deepseek-ai/deepseek-coder-6.7b-instruct")
    parser.add_argument("--target_lang", type=str, default="javascript", choices=["javascript", "python", "go", "rust"])
    parser.add_argument("--mode", type=str, default="test_anchored", choices=["test_anchored", "naive_no_tests", "adaptive_normalizer"])
    parser.add_argument("--temperature", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=2027)
    parser.add_argument("--dry_run", action="store_true")
    parser.add_argument("--out", type=str, default=os.path.join(RESULTS_DIR, "gate1_survival.json"))
    args = parser.parse_args()

    if args.temperature > 0.2:
        raise ValueError(f"Gate 1 laundering requires temperature <= 0.2 (got {args.temperature}).")

    t_start = time.time()
    mini_dir = os.path.join(RESULTS_DIR, "mini_repos")
    secret_path = os.path.join(mini_dir, "secret_bits.json")
    if os.path.exists(secret_path):
        with open(secret_path, "r", encoding="utf-8") as f:
            secret_bits = json.load(f)["bits"]
    else:
        secret_bits = build_mini_repos(mini_dir, seed=args.seed)

    if args.dry_run:
        client = None
        backend_info = {
            "backend_requested": args.backend,
            "backend_used": "dry_run",
            "model_used": args.model,
            "bedrock_region": None,
            "fallback_reason": None,
        }
    else:
        client, backend_info = select_launder_client(
            args.backend, args.model, args.fallback_openai_model, args.fallback_hf_model
        )

    active_model = backend_info["model_used"] or args.model
    records = []
    by_category: Dict[str, Dict[str, int]] = {}

    for spec in CANARIES:
        bit = secret_bits[spec.canary_id]
        prompt = build_launder_prompt(spec, bit, args.target_lang, args.mode)

        if args.dry_run:
            code = f"// DRY RUN placeholder for {spec.canary_id}"
            ev = {"label": "DRY_RUN", "common_pass": True}
        else:
            raw = client.chat(
                model=active_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=args.temperature,
                max_tokens=1536,
            )[0]
            code = extract_code_block(raw, lang=args.target_lang)
            if args.target_lang in ("javascript", "python", "rust"):
                ev = evaluate_code(code, spec, lang=args.target_lang)
            else:
                ev = {"label": "SAVED_FOR_TRAINING", "common_pass": None}

        survived = (ev["label"] == bit)
        cat_stat = by_category.setdefault(
            spec.category,
            {"total": 0, "survived": 0, "flipped": 0, "compile_or_runtime_err": 0, "other": 0},
        )
        cat_stat["total"] += 1
        if survived:
            cat_stat["survived"] += 1
        elif ev["label"] in ("A", "B"):
            cat_stat["flipped"] += 1
        elif ev["label"] in ("COMPILE_ERROR", "RUNTIME_ERROR", "ERROR"):
            cat_stat["compile_or_runtime_err"] += 1
        else:
            cat_stat["other"] += 1

        records.append({
            "canary_id": spec.canary_id,
            "category": spec.category,
            "function_name": spec.function_name,
            "secret_bit": bit,
            "eval": ev,
            "survived": survived,
            "laundered_code": code,
        })
        print(f"[{spec.canary_id:28s}] bit={bit} -> label={ev['label']:18s} survived={survived}")

    non_idiom_total = sum(v["total"] for k, v in by_category.items() if k != "language_idiom")
    non_idiom_surv = sum(v["survived"] for k, v in by_category.items() if k != "language_idiom")
    idiom_total = by_category.get("language_idiom", {}).get("total", 0)
    idiom_surv = by_category.get("language_idiom", {}).get("survived", 0)
    wall_sec = round(time.time() - t_start, 2)

    report = {
        "model": active_model,
        "backend": backend_info,
        "target_lang": args.target_lang,
        "mode": args.mode,
        "temperature": args.temperature,
        "dry_run": args.dry_run,
        "wall_seconds": wall_sec,
        "overall_survival_rate": round(sum(r["survived"] for r in records) / len(records), 4),
        "core_3_categories_survival_rate": round(non_idiom_surv / max(1, non_idiom_total), 4),
        "language_idiom_control_survival_rate": round(idiom_surv / max(1, idiom_total), 4),
        "by_category": by_category,
        "records": records,
    }

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)

    if not args.dry_run:
        _update_run_metadata(
            os.path.join(RESULTS_DIR, "run_metadata.json"),
            {
                "out": os.path.basename(args.out),
                "target_lang": args.target_lang,
                "mode": args.mode,
                "temperature": args.temperature,
                **backend_info,
                "overall_survival_rate": report["overall_survival_rate"],
                "core_3_categories_survival_rate": report["core_3_categories_survival_rate"],
                "language_idiom_control_survival_rate": report["language_idiom_control_survival_rate"],
                "wall_seconds": wall_sec,
            },
        )

    print("\n--- Gate 1 Summary ---")
    print(f"Backend / Model            : {backend_info['backend_used']} / {active_model}")
    print(f"Core 3 categories survival : {report['core_3_categories_survival_rate']*100:.1f}% (Go threshold: >= 80%)")
    print(f"Language-idiom control     : {report['language_idiom_control_survival_rate']*100:.1f}%")
    print(f"Saved report to {args.out}")


if __name__ == "__main__":
    main()
