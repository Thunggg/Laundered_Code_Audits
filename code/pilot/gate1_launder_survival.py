"""
Gate 1: Cross-Language Laundering Survival Test.

Measures whether functional canaries survive LLM code laundering (translation +
full identifier renaming) across:
  - Target languages: javascript (executable via Node), python, go, rust
  - Laundering modes:
      * test_anchored      : translates module + unit tests together (realistic repo laundering)
      * naive_no_tests     : translates function alone without tests
      * adaptive_normalizer: adversarial launderer instructed to normalize edge cases

Usage:
  python code/pilot/gate1_launder_survival.py --dry_run
  python code/pilot/gate1_launder_survival.py --model qwen/qwen-2.5-coder-32b-instruct --target_lang javascript --mode test_anchored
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


def build_launder_prompt(spec: CanarySpec, bit: str, target_lang: str, mode: str) -> str:
    py_code = spec.impl_a if bit == "A" else spec.impl_b

    test_block = ""
    if mode == "test_anchored":
        lines = []
        for tc in spec.common_tests:
            lines.append(f"  assert {spec.function_name}({', '.join(repr(a) for a in tc['args'])}) == {repr(tc['expected'])}")
        for tc in spec.discriminating_tests:
            exp = tc["expected_a"] if bit == "A" else tc["expected_b"]
            lines.append(f"  assert {spec.function_name}({', '.join(repr(a) for a in tc['args'])}) == {repr(exp)}")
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
        lang_hint = f"Target language: standard ES2020 JavaScript (plain `function {spec.function_name}(...)`, no external imports)."
    elif target_lang == "go":
        lang_hint = "Target language: idiomatic Go (package main)."
    elif target_lang == "rust":
        lang_hint = "Target language: idiomatic Rust."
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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, default="gpt-4o-mini")
    parser.add_argument("--target_lang", type=str, default="javascript", choices=["javascript", "python", "go", "rust"])
    parser.add_argument("--mode", type=str, default="test_anchored", choices=["test_anchored", "naive_no_tests", "adaptive_normalizer"])
    parser.add_argument("--seed", type=int, default=2027)
    parser.add_argument("--dry_run", action="store_true")
    parser.add_argument("--out", type=str, default=os.path.join(RESULTS_DIR, "gate1_survival.json"))
    args = parser.parse_args()

    mini_dir = os.path.join(RESULTS_DIR, "mini_repos")
    secret_path = os.path.join(mini_dir, "secret_bits.json")
    if os.path.exists(secret_path):
        with open(secret_path, "r", encoding="utf-8") as f:
            secret_bits = json.load(f)["bits"]
    else:
        secret_bits = build_mini_repos(mini_dir, seed=args.seed)

    client = None if args.dry_run else OpenAICompatClient()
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
                model=args.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=1024,
            )[0]
            code = extract_code_block(raw, lang=args.target_lang)
            if args.target_lang in ("javascript", "python"):
                ev = evaluate_code(code, spec, lang=args.target_lang)
            else:
                ev = {"label": "SAVED_FOR_TRAINING", "common_pass": None}

        survived = (ev["label"] == bit)
        cat_stat = by_category.setdefault(spec.category, {"total": 0, "survived": 0, "flipped": 0, "other_or_err": 0})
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

    report = {
        "model": args.model,
        "target_lang": args.target_lang,
        "mode": args.mode,
        "dry_run": args.dry_run,
        "overall_survival_rate": round(sum(r["survived"] for r in records) / len(records), 4),
        "core_3_categories_survival_rate": round(non_idiom_surv / max(1, non_idiom_total), 4),
        "language_idiom_control_survival_rate": round(idiom_surv / max(1, idiom_total), 4),
        "by_category": by_category,
        "records": records,
    }

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)

    print("\n--- Gate 1 Summary ---")
    print(f"Core 3 categories survival : {report['core_3_categories_survival_rate']*100:.1f}% (Go threshold: >= 80%)")
    print(f"Language-idiom control     : {report['language_idiom_control_survival_rate']*100:.1f}%")
    print(f"Saved report to {args.out}")


if __name__ == "__main__":
    main()
