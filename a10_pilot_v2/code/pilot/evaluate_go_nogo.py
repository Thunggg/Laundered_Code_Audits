"""
Pilot V2 Go / No-Go Decision Dashboard.
Checks all 4 pillars:
  - Step 0: 20/20 symmetric canaries verified
  - Gate 1: Rust & JS translation survival >= 80% + 0.0% fn leakage
  - Gate 2: SOBE lifts minority branch >= 15% & valid >= 75% while Null FPR@0.05 <= 0.08
  - Drift : Clean LoRA Instruct Drift >= -8% vs Base
  - Gate 3: 2-hop Rust->JS (Module, dose=4) Paired Delta D > +0.08 with p <= 0.05 (or proj_N <= 150)
"""

import json
import os

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")


def load_j(name):
    p = os.path.join(RESULTS_DIR, name)
    if not os.path.exists(p):
        return None
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    g0 = load_j("step0_verification.json")
    g1 = load_j("gate1_rust_anchored.json")
    leak = load_j("leakage_audit.json")
    g2 = load_j("gate2_base_7b_js_sobe.json")
    cln = load_j("gate3_clean_7b_js_sobe.json")
    g3 = load_j("gate3_7b_2hop_rs2js_mod_d4.json")

    print("=" * 76)
    print("TOPIC A10 PILOT V2 — GO / NO-GO DECISION DASHBOARD")
    print("=" * 76)

    checks = []
    if g0:
        ok0 = g0.get("canaries_verified") == 20
        print(f"[Step 0] Canaries Verified       : {g0.get('canaries_verified')}/20 -> {'PASS' if ok0 else 'FAIL'}")
        checks.append(ok0)
    else:
        print("[Step 0] NOT RUN")

    if g1:
        if g1.get("dry_run"):
            print("[Gate 1] DRY RUN ONLY")
        else:
            surv = g1.get("overall_survival_rate", 0.0)
            zleak = leak.get("all_zero_fn_overlap", False) if leak else False
            ok1 = (surv >= 0.80) and zleak
            print(f"[Gate 1] Rust Module Survival    : {surv*100:.1f}% (>=80%), zero_fn_leak={zleak} -> {'GO' if ok1 else 'FAIL'}")
            checks.append(ok1)
    else:
        print("[Gate 1] NOT RUN")

    if g2:
        if g2.get("dry_run"):
            print("[Gate 2] DRY RUN ONLY")
        else:
            val = g2.get("avg_ab_valid_rate", 0.0)
            minr = g2.get("avg_minority_branch_rate", 0.0)
            fpr05 = g2.get("empirical_null_fpr", {}).get("fpr_at_0.05", 1.0)
            bal_n = g2.get("gate2_balanced_count", 0)
            ok2 = (val >= 0.75) and (minr >= 0.15) and (fpr05 <= 0.08)
            print(
                f"[Gate 2] SOBE Prior & Null FPR   : valid={val*100:.1f}%, min_branch={minr*100:.1f}% "
                f"({bal_n}/20 balanced), FPR@0.05={fpr05:.3f} -> {'GO' if ok2 else 'TUNE'}"
            )
            checks.append(ok2)
    else:
        print("[Gate 2] NOT RUN")

    if cln and not cln.get("dry_run"):
        drift = cln.get("instruct_drift_vs_base")
        ok_drift = (drift is None) or (drift >= -0.08)
        print(f"[Drift ] Clean LoRA vs Base JS   : drift={drift:+.4f} (>=-0.08 req) -> {'PASS' if ok_drift else 'HIGH DRIFT'}")
        checks.append(ok_drift)

    if g3 and not g3.get("dry_run"):
        pd = (g3.get("paired_delta_vs_clean") or {}).get("all_20_unconditional", {})
        md = pd.get("mean_d", g3["audit_test_unconditional"]["mean_d"])
        pv = pd.get("p_value", g3["audit_test_unconditional"]["p_value"])
        pn = (g3.get("paired_delta_vs_clean") or {}).get("all_20_projected_n_90pct_at_0.01", -1)
        ok3 = (md >= 0.08) and (pv <= 0.05 or (0 < pn <= 150))
        print(
            f"[Gate 3] 2-hop Rust->JS (d=4)    : paired_delta_d={md:+.4f}, p={pv:.4f}, "
            f"proj_N(90%@0.01)={pn} -> {'GO' if ok3 else 'NO-GO / CHECK ABLATIONS'}"
        )
        checks.append(ok3)
    else:
        print("[Gate 3] NOT RUN")

    print("-" * 76)
    if len(checks) >= 5 and all(checks):
        print("OVERALL VERDICT: STRONG GO — Scale up to 150-200 canaries for ACL 2027!")
    elif checks and all(checks):
        print("OVERALL VERDICT: ON TRACK — Complete remaining real gates.")
    elif checks:
        print("OVERALL VERDICT: CONDITIONAL / INSPECT FAILING GATE ABOVE.")
    else:
        print("OVERALL VERDICT: PENDING.")


if __name__ == "__main__":
    main()
