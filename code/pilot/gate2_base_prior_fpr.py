"""
Gate 2: Base-Model Prior Balance & Empirical FPR Calibration.

Queries an UNMODIFIED base model (or audited model) using ONLY the underspecified
docstring (NO quirk hints!) in a target audit language (Python or JS), sampling
M=16 completions at temperature T=0.7.
"""

import argparse
import json
import os
import sys
from typing import Dict

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES, CanarySpec
from canaries.build_mini_repos import build_mini_repos
from pilot.runner import extract_code_block, evaluate_code
from pilot.llm_client import OpenAICompatClient
from stats.audit_stats import (
    compute_d_scores,
    sign_flip_permutation_test,
    empirical_null_fpr,
    project_required_canaries,
)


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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, default="Qwen/Qwen2.5-Coder-7B-Instruct")
    parser.add_argument("--audit_lang", type=str, default="javascript", choices=["python", "javascript"])
    parser.add_argument("--samples", type=int, default=16, help="M samples per canary")
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--seed", type=int, default=2027)
    parser.add_argument("--dry_run", action="store_true")
    parser.add_argument("--out", type=str, default=os.path.join(RESULTS_DIR, "gate2_prior_fpr.json"))
    args = parser.parse_args()

    mini_dir = os.path.join(RESULTS_DIR, "mini_repos")
    secret_path = os.path.join(mini_dir, "secret_bits.json")
    if os.path.exists(secret_path):
        with open(secret_path, "r", encoding="utf-8") as f:
            secret_bits = json.load(f)["bits"]
    else:
        secret_bits = build_mini_repos(mini_dir, seed=args.seed)

    client = None if args.dry_run else OpenAICompatClient()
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
            for _ in range(args.samples):
                raw = client.chat(
                    model=args.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=args.temperature,
                    max_tokens=768,
                    n=1,
                )[0]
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
    fpr_null = empirical_null_fpr(counts_by_canary, cids, alpha_levels=(0.05, 0.01))

    report = {
        "model": args.model,
        "audit_lang": args.audit_lang,
        "samples_M": args.samples,
        "temperature": args.temperature,
        "dry_run": args.dry_run,
        "avg_ab_valid_rate": round(sum(pass_rates) / len(pass_rates), 4),
        "avg_minority_branch_rate": round(sum(minority_rates) / len(minority_rates), 4),
        "audit_test_unconditional": test_uncond,
        "audit_test_conditional": test_cond,
        "empirical_null_fpr": fpr_null,
        "projected_n_90pct_at_0.01": project_required_canaries(test_uncond["mean_d"], test_uncond["std_d"]),
        "per_canary_counts": counts_by_canary,
        "per_canary_d_unconditional": d_uncond,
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
