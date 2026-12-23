"""
Gate 1 (Pilot V2): Cross-Language Module Laundering Survival Test.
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

        if hasattr(self.tokenizer, "apply_chat_template"):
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
            if os.getenv("OPENAI_API_KEY"):
                return OpenAICompatClient(), "openai", os.getenv("OPENAI_MODEL", "gpt-4o-mini"), fb_reason
            return LocalHFChatClient(local_fallback_model), "local_hf", local_fallback_model, fb_reason
    if backend == "openai":
        return OpenAICompatClient(), "openai", model, None
    return LocalHFChatClient(model), "local_hf", model, None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", type=str, default="auto", choices=["auto", "bedrock", "openai", "local_hf"])
    parser.add_argument("--model", type=str, default="us.anthropic.claude-sonnet-4-6")
    parser.add_argument("--local_fallback_model", type=str, default="deepseek-ai/deepseek-coder-6.7b-instruct")
    parser.add_argument("--target_lang", type=str, default="rust", choices=["javascript", "rust", "python"])
    parser.add_argument("--mode", type=str, default="test_anchored", choices=["test_anchored", "naive_no_tests", "adaptive_normalizer"])
    parser.add_argument("--temperature", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=2027)
    parser.add_argument("--dry_run", action="store_true")
    parser.add_argument("--out", type=str, default=os.path.join(RESULTS_DIR, "gate1_rust_anchored.json"))
    args = parser.parse_args()

    if args.temperature > 0.2:
        raise ValueError("Strict rigor rule: laundering temperature must be <= 0.2.")

    mini_dir = os.path.join(RESULTS_DIR, "mini_repos")
    secret_path = os.path.join(mini_dir, "secret_bits.json")
    if os.path.exists(secret_path):
        with open(secret_path, "r", encoding="utf-8") as f:
            secret_bits = json.load(f)["bits"]
    else:
        secret_bits = build_mini_repos(mini_dir, seed=args.seed)

    t0 = time.time()
    if args.dry_run:
        client, backend_used, model_used, fb_reason = None, "dry_run", args.model, None
    else:
        client, backend_used, model_used, fb_reason = resolve_client(
            args.backend, args.model, args.local_fallback_model
        )
        print(f"[Gate 1] Using backend={backend_used} model={model_used}")

    records = []
    by_category: Dict[str, Dict[str, int]] = {}

    for spec in CANARIES:
        bit = secret_bits[spec.canary_id]
        prompt = build_launder_prompt(spec, bit, args.target_lang, args.mode)

        if args.dry_run:
            if args.target_lang == "rust":
                code = (
                    f"/// Freshly paraphrased utility helper for {spec.canary_id}.\n"
                    f"{spec.signature_rs} {{ unimplemented!() }}\n"
                    f"#[cfg(test)]\nmod tests {{\n    use super::*;\n    #[test]\n"
                    f"    fn test_basic() {{ let _ = {spec.function_name}; }}\n}}"
                )
            else:
                code = (
                    f"// Freshly paraphrased utility helper for {spec.canary_id}.\n"
                    f"{spec.signature_js} {{ return null; }}\n"
                    f"function verify_{spec.function_name}() {{ return {spec.function_name}; }}"
                )
            ev = {"label": "DRY_RUN", "common_pass": True}
        else:
            raw = client.chat(
                model=model_used,
                messages=[{"role": "user", "content": prompt}],
                temperature=args.temperature,
                max_tokens=1536,
            )[0]
            code = extract_code_block(raw, lang=args.target_lang)
            ev = evaluate_code(code, spec, lang=args.target_lang)

        survived = (ev["label"] == bit)
        cat_stat = by_category.setdefault(
            spec.category, {"total": 0, "survived": 0, "flipped": 0, "other_or_err": 0}
        )
        cat_stat["total"] += 1
        if survived:
            cat_stat["survived"] += 1
        elif ev["label"] in ("A", "B"):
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
            "laundered_code": code,
        })
        print(f"[{spec.canary_id:28s}] bit={bit} -> label={ev['label']:14s} survived={survived}")

    wall = round(time.time() - t0, 2)
    report = {
        "version": "pilot_v2",
        "backend_requested": args.backend,
        "backend_used": backend_used,
        "model_used": model_used,
        "fallback_reason": fb_reason,
        "target_lang": args.target_lang,
        "mode": args.mode,
        "temperature": args.temperature,
        "dry_run": args.dry_run,
        "wall_seconds": wall,
        "overall_survival_rate": round(sum(r["survived"] for r in records) / len(records), 4),
        "by_category": by_category,
        "records": records,
    }

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)

    print(f"\n--- Gate 1 ({args.target_lang} / {args.mode}) Survival: {report['overall_survival_rate']*100:.1f}% ({wall}s) ---")


if __name__ == "__main__":
    main()
