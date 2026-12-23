"""
Aggregates Gate 1, Gate 2, and Gate 3 reports into a single Go / Conditional / No-Go
decision before committing 9 weeks to the full 200-canary ACL 2027 study.
"""

import json
import os

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")


def load_json(path):
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    g0 = load_json(os.path.join(RESULTS_DIR, "step0_verification.json"))
    g1 = load_json(os.path.join(RESULTS_DIR, "gate1_survival.json"))
    g2 = load_json(os.path.join(RESULTS_DIR, "gate2_prior_fpr.json"))
    g3 = load_json(os.path.join(RESULTS_DIR, "gate3_transfer.json"))

    print("=" * 72)
    print("TOPIC A10 PILOT — GO / NO-GO DECISION DASHBOARD")
    print("=" * 72)

    verdicts = []

    if g0:
        ok0 = g0.get("canaries_verified") == 20
        print(f"[Step 0] Canaries Verified       : {g0.get('canaries_verified')}/20 -> {'PASS' if ok0 else 'FAIL'}")
        verdicts.append(ok0)
    else:
        print("[Step 0] NOT RUN YET (run: python code/pilot/step0_verify_pilot.py)")

    if g1:
        if g1.get("dry_run"):
            print("[Gate 1] DRY RUN ONLY — run with real LLM API to evaluate translation survival.")
        else:
            core_surv = g1.get("core_3_categories_survival_rate", 0.0)
            idiom_surv = g1.get("language_idiom_control_survival_rate", 0.0)
            ok1 = core_surv >= 0.80
            print(
                f"[Gate 1] Translation Survival    : Core 3 = {core_surv*100:.1f}% (>=80% req), "
                f"Idiom Ctrl = {idiom_surv*100:.1f}% -> {'GO' if ok1 else 'NO-GO / REDESIGN QUIRKS'}"
            )
            verdicts.append(ok1)
    else:
        print("[Gate 1] NOT RUN YET (run: python code/pilot/gate1_launder_survival.py ...)")

    if g2:
        if g2.get("dry_run"):
            print("[Gate 2] DRY RUN ONLY — run with real base model to measure prior & FPR.")
        else:
            min_rate = g2.get("avg_minority_branch_rate", 0.0)
            fpr05 = g2.get("empirical_null_fpr", {}).get("fpr_at_0.05", 1.0)
            ok2 = (min_rate >= 0.15) and (fpr05 <= 0.08)
            print(
                f"[Gate 2] Base Prior & FPR        : Minority={min_rate*100:.1f}% (>=15% req), "
                f"Null FPR@0.05={fpr05:.3f} -> {'GO' if ok2 else 'TUNE DOCSTRINGS'}"
            )
            verdicts.append(ok2)
    else:
        print("[Gate 2] NOT RUN YET (run: python code/pilot/gate2_base_prior_fpr.py ...)")

    if g3:
        res = g3.get("audit_test_unconditional", {})
        mean_d = res.get("mean_d", 0.0)
        pval = res.get("p_value", 1.0)
        proj_n = g3.get("projected_n_90pct_at_0.01", -1)
        ok3 = (mean_d > 0.05) and (pval <= 0.05 or (0 < proj_n <= 200))
        print(
            f"[Gate 3] Cross-Lingual Transfer  : mean_d={mean_d:+.4f}, p={pval:.4f}, "
            f"Projected N(90%@0.01)={proj_n} -> {'GO' if ok3 else 'CHECK DOSE/7B SCALING'}"
        )
        verdicts.append(ok3)
    else:
        print("[Gate 3] NOT RUN YET (run: code/pilot/gate3_micro_finetune.py + gate3_eval_local_hf.py)")

    print("-" * 72)
    if len(verdicts) == 4 and all(verdicts):
        print("OVERALL VERDICT: STRONG GO — Scale up to 200 canaries for ACL 2027!")
    elif verdicts and all(verdicts):
        print("OVERALL VERDICT: ON TRACK — Complete remaining real gates to finalize Go/No-Go.")
    elif verdicts:
        print("OVERALL VERDICT: CONDITIONAL / NEEDS TUNING — Inspect failing gate above before scaling.")
    else:
        print("OVERALL VERDICT: PENDING — Start with `python code/pilot/step0_verify_pilot.py`.")


if __name__ == "__main__":
    main()
