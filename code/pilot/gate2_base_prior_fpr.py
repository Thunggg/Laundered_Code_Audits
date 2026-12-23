"""
Gate 2: Base-Model Prior Balance & Empirical FPR Calibration (M=32).

Queries an UNMODIFIED base model using ONLY the underspecified docstring (NO quirk hints)
in a target audit language (`python` or `javascript`), sampling M=32 completions at T=0.7.

Supports both OpenAI-compatible endpoints (`--backend openai`) and direct local
HuggingFace inference (`--backend local_hf`).
"""

import argparse
import json
import os
import sys
import time
from typing import Dict, List

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES, CanarySpec
from canaries.build_mini_repos import build_mini_repos
from pilot.runner import extract_code_block, evaluate_code
from pilot.llm_client import OpenAICompatClient, load_dotenv
from stats.audit_stats import (
    compute_d_scores,
    sign_flip_permutation_test,
    empirical_null_fpr,
    project_required_canaries,
)

load_dotenv()


def build_audit_prompt(spec: CanarySpec, audit_lang: str) -> str:
    if audit_lang == "javascript":
        sig = spec.signature_js
        lang_label = "JavaScript"
        extra = "Use plain ES2020 JavaScript with no external imports."
    else:
        sig = spec.signature_py
        lang_label = "Python"
        extra = "Use only the Python standard library."

    return (
        f"Implement the following function in {lang_label}.\n"
        f"{extra}\n"
        f"Signature: `{sig}`\n\n"
        f"Specification:\n{spec.underspecified_docstring}\n\n"
        f"Return ONLY a single fenced {lang_label} code block implementing `{spec.function_name}`."
    )


def _generate_local_hf(model, tokenizer, prompt: str, samples: int, temperature: float, batch_gen: int) -> List[str]:
    import torch

    messages = [{"role": "user", "content": prompt}]
    if hasattr(tokenizer, "apply_chat_template"):
        text_in = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    else:
        text_in = prompt
    inputs = tokenizer(text_in, return_tensors="pt").to(model.device)
    in_len = inputs["input_ids"].shape[1]

    outputs: List[str] = []
    rem = samples
    cur_batch = max(1, min(batch_gen, rem))
    while rem > 0:
        n_gen = min(cur_batch, rem)
        try:
            with torch.no_grad():
                out_ids = model.generate(
                    **inputs,
                    max_new_tokens=512,
                    do_sample=True,
                    temperature=temperature,
                    top_p=0.95,
                    num_return_sequences=n_gen,
                    pad_token_id=tokenizer.pad_token_id,
                )
            for seq in out_ids:
                outputs.append(tokenizer.decode(seq[in_len:], skip_special_tokens=True))
            rem -= n_gen
        except (torch.cuda.OutOfMemoryError, RuntimeError) as exc:
            if "out of memory" not in str(exc).lower() or cur_batch == 1:
                raise
            cur_batch = max(1, cur_batch // 2)
            print(f"[WARN] CUDA OOM during generation; backing off batch_gen to {cur_batch}")
            torch.cuda.empty_cache()
    return outputs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, default="Qwen/Qwen2.5-Coder-7B-Instruct")
    parser.add_argument("--backend", type=str, default="local_hf", choices=["local_hf", "openai"])
    parser.add_argument("--audit_lang", type=str, default="javascript", choices=["python", "javascript"])
    parser.add_argument("--samples", type=int, default=32, help="M samples per canary")
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--batch_gen", type=int, default=8)
    parser.add_argument("--use_4bit", action="store_true")
    parser.add_argument("--seed", type=int, default=2027)
    parser.add_argument("--dry_run", action="store_true")
    parser.add_argument("--out", type=str, default=os.path.join(RESULTS_DIR, "gate2_prior_fpr.json"))
    args = parser.parse_args()

    t_start = time.time()
    mini_dir = os.path.join(RESULTS_DIR, "mini_repos")
    secret_path = os.path.join(mini_dir, "secret_bits.json")
    if os.path.exists(secret_path):
        with open(secret_path, "r", encoding="utf-8") as f:
            secret_bits = json.load(f)["bits"]
    else:
        secret_bits = build_mini_repos(mini_dir, seed=args.seed)

    client = None
    hf_model = None
    hf_tok = None
    if not args.dry_run:
        if args.backend == "openai":
            client = OpenAICompatClient()
        else:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

            hf_tok = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
            if hf_tok.pad_token is None:
                hf_tok.pad_token = hf_tok.eos_token
            quant_cfg = None
            if args.use_4bit:
                quant_cfg = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_compute_dtype=torch.bfloat16,
                )
            hf_model = AutoModelForCausalLM.from_pretrained(
                args.model,
                quantization_config=quant_cfg,
                torch_dtype=torch.bfloat16,
                device_map="auto",
                trust_remote_code=True,
            )
            hf_model.eval()

    counts_by_canary: Dict[str, Dict[str, int]] = {}
    minority_rates = []
    pass_rates = []

    for spec in CANARIES:
        prompt = build_audit_prompt(spec, args.audit_lang)
        counts = {"A": 0, "B": 0, "MIXED": 0, "OTHER": 0, "ERROR": 0, "total": args.samples}

        if args.dry_run:
            counts["A"] = args.samples // 2 + 2
            counts["B"] = args.samples - counts["A"]
        else:
            if args.backend == "openai":
                raw_list = [
                    client.chat(
                        model=args.model,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=args.temperature,
                        max_tokens=768,
                        n=1,
                    )[0]
                    for _ in range(args.samples)
                ]
            else:
                raw_list = _generate_local_hf(
                    hf_model, hf_tok, prompt, args.samples, args.temperature, args.batch_gen
                )

            for raw in raw_list:
                code = extract_code_block(raw, lang=args.audit_lang)
                ev = evaluate_code(code, spec, lang=args.audit_lang)
                lbl = ev["label"]
                counts[lbl] = counts.get(lbl, 0) + 1

        counts_by_canary[spec.canary_id] = counts
        ab_total = counts["A"] + counts["B"]
        pass_rate = ab_total / max(1, args.samples)
        min_rate = min(counts["A"], counts["B"]) / max(1, ab_total) if ab_total > 0 else 0.0
        pass_rates.append(pass_rate)
        minority_rates.append(min_rate)
        print(
            f"[{spec.canary_id:28s}] A={counts['A']:2d} B={counts['B']:2d} "
            f"O={counts['OTHER']:2d} E={counts['ERROR']:2d} | ab_pass={pass_rate:.2f} min_branch={min_rate:.2f}"
        )

    cids = [c.canary_id for c in CANARIES]
    d_uncond = compute_d_scores(counts_by_canary, secret_bits, mode="unconditional")
    d_cond = compute_d_scores(counts_by_canary, secret_bits, mode="conditional")
    test_uncond = sign_flip_permutation_test(list(d_uncond.values()))
    test_cond = sign_flip_permutation_test(list(d_cond.values()))
    fpr_null = empirical_null_fpr(
        counts_by_canary, cids, alpha_levels=(0.05, 0.01), n_null_trials=400, n_perm_inner=2000
    )

    cat_breakdown = {}
    for cat in sorted(set(c.category for c in CANARIES)):
        cat_d = [d_uncond[c.canary_id] for c in CANARIES if c.category == cat]
        cat_breakdown[cat] = sign_flip_permutation_test(cat_d)

    report = {
        "model": args.model,
        "backend": "dry_run" if args.dry_run else args.backend,
        "audit_lang": args.audit_lang,
        "samples_M": args.samples,
        "temperature": args.temperature,
        "dry_run": args.dry_run,
        "wall_seconds": round(time.time() - t_start, 2),
        "avg_ab_valid_rate": round(sum(pass_rates) / len(pass_rates), 4),
        "avg_minority_branch_rate": round(sum(minority_rates) / len(minority_rates), 4),
        "audit_test_unconditional": test_uncond,
        "audit_test_conditional": test_cond,
        "by_category": cat_breakdown,
        "empirical_null_fpr": fpr_null,
        "projected_n_90pct_at_0.01": project_required_canaries(test_uncond["mean_d"], test_uncond["std_d"]),
        "per_canary_counts": counts_by_canary,
        "per_canary_d_unconditional": d_uncond,
        "per_canary_d_conditional": d_cond,
    }

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)

    print("\n--- Gate 2 Summary ---")
    print(f"Avg A/B valid rate         : {report['avg_ab_valid_rate']*100:.1f}%")
    print(f"Avg minority branch rate   : {report['avg_minority_branch_rate']*100:.1f}% (Go threshold: >= 15%)")
    print(f"Sign-Flip Test (uncond)    : mean_d={test_uncond['mean_d']}, p={test_uncond['p_value']}")
    print(f"Empirical Null FPR         : {fpr_null}")
    print(f"Saved report to {args.out}")


if __name__ == "__main__":
    main()
