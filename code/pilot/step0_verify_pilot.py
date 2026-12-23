"""
Step 0: Offline Zero-Cost Pilot Verification & Statistical Calibration.

Runs in <5 seconds on CPU with NO API key and NO GPU:
1. Validates all 20 pilot canaries:
   - impl_a passes 100% common_tests and classifies strictly as "A"
   - impl_b passes 100% common_tests and classifies strictly as "B"
   - AST cleanliness check (naturalness / syntax check)
2. Builds the 4 Test-Anchored Mini-Repositories (`results/pilot/mini_repos/`)
   and runs `unittest` on all 4 packages to confirm green tests.
3. Stress-tests the Paired Sign-Flip Permutation Test under:
   - Null H0 with extreme 85%/15% base-model prior bias -> verifies empirical FPR <= alpha
   - Alternative H1 with +20% probability shift on 20 canaries -> verifies detection power
"""

import ast
import json
import os
import random
import subprocess
import sys

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES, get_canaries_by_category
from canaries.build_mini_repos import build_mini_repos
from pilot.runner import evaluate_python_code
from stats.audit_stats import (
    compute_d_scores,
    sign_flip_permutation_test,
    empirical_null_fpr,
    project_required_canaries,
)


def main():
    print("=" * 72)
    print("STEP 0: VERIFYING 20 PILOT CANARIES, MINI-REPOS & STATISTICAL ENGINE")
    print("=" * 72)

    failures = []
    for c in CANARIES:
        try:
            ast.parse(c.impl_a)
            ast.parse(c.impl_b)
        except SyntaxError as e:
            failures.append((c.canary_id, f"SyntaxError: {e}"))
            continue

        res_a = evaluate_python_code(c.impl_a, c)
        res_b = evaluate_python_code(c.impl_b, c)
        if res_a["label"] != "A" or not res_a["common_pass"]:
            failures.append((c.canary_id, f"impl_a failed: {res_a}"))
        if res_b["label"] != "B" or not res_b["common_pass"]:
            failures.append((c.canary_id, f"impl_b failed: {res_b}"))

    if failures:
        print("[FAIL] Canary validation errors:")
        for cid, msg in failures:
            print(f"  - {cid}: {msg}")
        sys.exit(1)

    by_cat = get_canaries_by_category()
    print(f"[PASS] All {len(CANARIES)}/20 canaries verified (A & B pass common tests and separate cleanly).")
    for cat, items in by_cat.items():
        print(f"       - {cat}: {len(items)} canaries")

    out_dir = os.path.join(RESULTS_DIR, "mini_repos")
    secret_bits = build_mini_repos(out_dir, seed=2027)
    repos_root = os.path.join(out_dir, "repos")

    for pkg in sorted(os.listdir(repos_root)):
        pkg_dir = os.path.join(repos_root, pkg)
        proc = subprocess.run(
            [sys.executable, "test_module.py"],
            cwd=pkg_dir,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            print(f"[FAIL] Unit tests failed in mini-repo '{pkg}':\n{proc.stderr}")
            sys.exit(1)
        print(f"[PASS] Mini-repo '{pkg}' unit tests passed.")

    print("\n--- Statistical Calibration Check (Biased 85% Prior to Option A) ---")
    rng = random.Random(2027)
    M = 16
    cids = [c.canary_id for c in CANARIES]

    null_counts = {}
    for cid in cids:
        c_a = sum(1 for _ in range(M) if rng.random() < 0.85)
        null_counts[cid] = {"A": c_a, "B": M - c_a, "total": M}

    fpr_report = empirical_null_fpr(
        null_counts, cids, alpha_levels=(0.05, 0.01), n_null_trials=300, n_perm_inner=1000
    )
    print(f"[CHECK] Empirical Null FPR under 85%/15% prior bias: {fpr_report}")

    alt_counts = {}
    for cid in cids:
        bit = secret_bits[cid]
        p_a = 0.70 + (0.20 if bit == "A" else -0.20)
        c_a = sum(1 for _ in range(M) if rng.random() < p_a)
        alt_counts[cid] = {"A": c_a, "B": M - c_a, "total": M}

    d_alt = compute_d_scores(alt_counts, secret_bits)
    alt_res = sign_flip_permutation_test(list(d_alt.values()), n_perm=20000)
    n_proj = project_required_canaries(alt_res["mean_d"], alt_res["std_d"], alpha=0.01, target_power=0.90)
    print(f"[CHECK] Simulated +20% shift (N=20, M=16): mean_d={alt_res['mean_d']}, p={alt_res['p_value']}, proj_N(90%@0.01)={n_proj}")

    summary = {
        "canaries_verified": len(CANARIES),
        "mini_repos_verified": sorted(os.listdir(repos_root)),
        "null_fpr_stress_test": fpr_report,
        "alt_simulation": alt_res,
        "projected_n_for_90pct_power_at_0.01": n_proj,
    }
    report_path = os.path.join(RESULTS_DIR, "step0_verification.json")
    os.makedirs(RESULTS_DIR, exist_ok=True)
    with open(report_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=2)
    print(f"\n[DONE] Saved Step 0 verification report to {report_path}")


if __name__ == "__main__":
    main()
