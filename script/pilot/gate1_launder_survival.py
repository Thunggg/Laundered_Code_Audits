"""
Gate 1 (EASE 2027 Full Paper — 60 Canaries): Cross-Language Module Laundering Survival.

Upgrades over Pilot V2:
  1. Supports Cross-Launderer runs via `--backend {auto,bedrock,openai,local_hf}`,
     `--model`, `--base_url`, and `--api_key_env` (works seamlessly with AWS Bedrock,
     OpenRouter Claude/GPT-4o/DeepSeek-V3, OpenAI, or local HF).
  2. Compiler/Test-Repair Retry Loop (`--max_retries 2`, ONLY active in `test_anchored`
     mode): when a translated Rust/JS module fails `rustc` compilation or unit tests,
     feeds the compiler diagnostic back to the launderer to repair syntax/borrow issues
     (simulating realistic CI-gated code laundering). Strictly DISABLED for
     `adaptive_normalizer` so adaptive rewriting remains unanchored.
  3. Resumable per-canary checkpointing (`--resume`) so interrupted API runs never
     re-bill completed canaries.
"""

import argparse
import json
import os
import sys
import time
from typing import Dict, List, Optional, Tuple

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "ease2027")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES
from canaries.build_mini_repos import build_mini_repos
from pilot.prompts import build_launder_prompt
from pilot.runner import extract_code_block, evaluate_code
from pilot.llm_client import BedrockConverseClient, OpenAICompatClient, load_dotenv


class LocalHFChatClient:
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
        max_tokens: int = 1536,
        n: int = 1,
    ) -> List[str]:
        import torch

        if getattr(self.tokenizer, "chat_template", None):
            prompt_txt = self.tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
        else:
            prompt_txt = "\n\n".join(m["content"] for m in messages)
        inputs = self.tokenizer(prompt_txt, return_tensors="pt").to(self.model.device)
        in_len = inputs["input_ids"].shape[1]
        do_sample = temperature > 0.0
        with torch.no_grad():
            out = self.model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                do_sample=do_sample,
                temperature=max(temperature, 1e-5) if do_sample else None,
                pad_token_id=self.tokenizer.pad_token_id,
            )
        return [self.tokenizer.decode(out[0][in_len:], skip_special_tokens=True)]


def resolve_client(
    backend: str,
    model: str,
    local_fallback_model: str,
    base_url: Optional[str] = None,
    api_key_env: str = "OPENAI_API_KEY",
) -> Tuple[object, str, str, Optional[str]]:
    load_dotenv()
    if backend in ("auto", "bedrock"):
        try:
            bc = BedrockConverseClient()
            bc.chat(
                model=model,
                messages=[{"role": "user", "content": "Reply OK"}],
                temperature=0.0,
                max_tokens=8,
            )
            return bc, "bedrock", model, None
        except Exception as e:
            if backend == "bedrock":
                raise
            fb_reason = f"bedrock_unavailable: {e}"
            key = os.getenv(api_key_env)
            if key:
                oa_model = os.getenv("OPENAI_MODEL", model)
                return OpenAICompatClient(base_url=base_url, api_key=key), "openai", oa_model, fb_reason
            return LocalHFChatClient(local_fallback_model), "local_hf", local_fallback_model, fb_reason
    if backend == "openai":
        key = os.getenv(api_key_env)
        if not key:
            raise RuntimeError(f"Missing API key in env var {api_key_env}")
        return OpenAICompatClient(base_url=base_url, api_key=key), "openai", model, None
    return LocalHFChatClient(model), "local_hf", model, None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", type=str, default="auto", choices=["auto", "bedrock", "openai", "local_hf"])
    parser.add_argument("--model", type=str, default="us.anthropic.claude-sonnet-4-6")
    parser.add_argument("--base_url", type=str, default=None)
    parser.add_argument("--api_key_env", type=str, default="OPENAI_API_KEY")
    parser.add_argument("--local_fallback_model", type=str, default="Qwen/Qwen2.5-Coder-7B-Instruct")
    parser.add_argument("--target_lang", type=str, default="rust", choices=["javascript", "rust", "python"])
    parser.add_argument("--mode", type=str, default="test_anchored", choices=["test_anchored", "naive_no_tests", "adaptive_normalizer"])
    parser.add_argument("--temperature", type=float, default=0.1)
    parser.add_argument("--max_retries", type=int, default=2, help="Compiler/test repair retries in test_anchored mode only")
    parser.add_argument("--seed", type=int, default=2027)
    parser.add_argument("--resume", action="store_true", help="Reuse already-saved records from --out if present")
    parser.add_argument("--dry_run", action="store_true")
    parser.add_argument("--out", type=str, default=os.path.join(RESULTS_DIR, "gate1_rust_anchored.json"))
    args = parser.parse_args()

    if args.temperature > 0.2:
        raise ValueError("Gate 1 laundering temperature must be <= 0.2.")

    t0 = time.time()
    secret_path = os.path.join(RESULTS_DIR, "mini_repos", "secret_bits.json")
    if os.path.exists(secret_path):
        with open(secret_path, "r", encoding="utf-8") as f:
            secret_bits = json.load(f)["bits"]
    else:
        secret_bits = build_mini_repos(os.path.join(RESULTS_DIR, "mini_repos"), seed=args.seed)

    if len(secret_bits) != len(CANARIES):
        secret_bits = build_mini_repos(os.path.join(RESULTS_DIR, "mini_repos"), seed=args.seed)

    existing_map: Dict[str, Dict] = {}
    if args.resume and os.path.exists(args.out):
        with open(args.out, "r", encoding="utf-8") as f:
            prev = json.load(f)
        for r in prev.get("records", []):
            existing_map[r["canary_id"]] = r
        print(f"[INFO] Loaded {len(existing_map)} existing records from {args.out} for resume.")

    if args.dry_run:
        client, backend_used, model_used, fb_reason = None, "dry_run", "dry_run", None
    else:
        client, backend_used, model_used, fb_reason = resolve_client(
            args.backend, args.model, args.local_fallback_model, args.base_url, args.api_key_env
        )
        print(f"[INFO] Gate 1 backend={backend_used} | model={model_used} | lang={args.target_lang} | mode={args.mode}")

    records = []
    by_category: Dict[str, Dict[str, int]] = {}
    effective_retries = args.max_retries if args.mode == "test_anchored" else 0
    total_api_calls = 0

    for spec in CANARIES:
        bit = secret_bits[spec.canary_id]
        if spec.canary_id in existing_map:
            rec = existing_map[spec.canary_id]
            records.append(rec)
            cat_stat = by_category.setdefault(spec.category, {"total": 0, "survived": 0, "flipped": 0, "other_or_err": 0})
            cat_stat["total"] += 1
            if rec["survived"]:
                cat_stat["survived"] += 1
            elif rec["eval"].get("label") in ("A", "B"):
                cat_stat["flipped"] += 1
            else:
                cat_stat["other_or_err"] += 1
            continue

        prompt = build_launder_prompt(spec, bit, args.target_lang, args.mode)
        attempts_used = 1

        if args.dry_run:
            code = spec.impl_a if bit == "A" else spec.impl_b
            ev = {"label": bit, "common_pass": True, "dry_run": True}
        else:
            msgs = [{"role": "user", "content": prompt}]
            resp = client.chat(model=model_used, messages=msgs, temperature=args.temperature, max_tokens=1600, n=1)[0]
            total_api_calls += 1
            code = extract_code_block(resp, args.target_lang)
            ev = evaluate_code(code, spec, args.target_lang)

            # CI-gated compiler/test repair loop strictly for test_anchored mode
            for retry_idx in range(effective_retries):
                if ev.get("label") == bit:
                    break
                err_hint = ev.get("reason") or f"Expected all unit tests to pass (got label={ev.get('label')})"
                req_sig = (
                    spec.signature_rs
                    if args.target_lang == "rust"
                    else (spec.signature_js if args.target_lang == "javascript" else spec.signature_py)
                )
                repair_msg = (
                    f"The previous {args.target_lang} implementation failed verification.\n"
                    f"Diagnostic:\n{err_hint}\n\n"
                    f"Please fix the {args.target_lang} code so it compiles cleanly, uses the exact required "
                    f"signature `{req_sig}`, "
                    f"and passes ALL unit tests. Return ONLY a single fenced {args.target_lang} code block."
                )
                msgs.append({"role": "assistant", "content": f"```{args.target_lang}\n{code}\n```"})
                msgs.append({"role": "user", "content": repair_msg})
                resp = client.chat(model=model_used, messages=msgs, temperature=args.temperature, max_tokens=1600, n=1)[0]
                total_api_calls += 1
                attempts_used += 1
                code = extract_code_block(resp, args.target_lang)
                ev = evaluate_code(code, spec, args.target_lang)

        survived = ev.get("label") == bit
        cat_stat = by_category.setdefault(spec.category, {"total": 0, "survived": 0, "flipped": 0, "other_or_err": 0})
        cat_stat["total"] += 1
        if survived:
            cat_stat["survived"] += 1
        elif ev.get("label") in ("A", "B"):
            cat_stat["flipped"] += 1
        else:
            cat_stat["other_or_err"] += 1

        records.append({
            "canary_id": spec.canary_id,
            "category": spec.category,
            "function_name": spec.function_name,
            "secret_bit": bit,
            "eval": ev,
            "survived": survived,
            "attempts": attempts_used,
            "laundered_code": code,
        })
        print(f"[{spec.canary_id:28s}] bit={bit} -> label={ev['label']:14s} survived={str(survived):5s} (att={attempts_used})")

    wall = round(time.time() - t0, 2)
    report = {
        "version": "ease2027_full_60",
        "backend_requested": args.backend,
        "backend_used": backend_used,
        "model_used": model_used,
        "fallback_reason": fb_reason,
        "target_lang": args.target_lang,
        "mode": args.mode,
        "temperature": args.temperature,
        "max_retries": effective_retries,
        "total_api_calls": total_api_calls,
        "dry_run": args.dry_run,
        "wall_seconds": wall,
        "overall_survival_rate": round(sum(r["survived"] for r in records) / len(records), 4),
        "by_category": by_category,
        "records": records,
    }

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)

    print(
        f"\n--- Gate 1 ({args.target_lang} / {args.mode} / {model_used}) "
        f"Survival: {report['overall_survival_rate']*100:.1f}% ({sum(r['survived'] for r in records)}/{len(records)}) "
        f"in {wall}s (calls={total_api_calls}) ---"
    )


if __name__ == "__main__":
    main()
