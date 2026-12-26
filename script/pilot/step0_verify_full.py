"""
Step 0 (EASE 2027 Full Paper): Offline Zero-Cost Verification for All 60 Canaries.
"""

import ast
import json
import os
import random
import shutil
import subprocess
import sys

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "ease2027")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES, get_canaries_by_category
from canaries.build_mini_repos import build_mini_repos
from pilot.prompts import build_audit_prompt
from pilot.runner import evaluate_python_code, _normalize_equal
from pilot.rust_verify import build_rust_harness_source, parse_rust_signature
from pilot.sanitize_for_training import GENERIC_ALIASES
from stats.audit_stats import empirical_null_fpr


def main():
    print("=" * 76)
    print("STEP 0 (EASE 2027 FULL PAPER): VERIFYING 60 SYMMETRIC CANARIES (20/20/20)")
    print("=" * 76)

    failures = []
    seen_cids, seen_fns, seen_aliases = set(), set(), set()

    for c in CANARIES:
        if c.canary_id in seen_cids:
            failures.append((c.canary_id, "Duplicate canary_id"))
        seen_cids.add(c.canary_id)

        if c.function_name in seen_fns:
            failures.append((c.canary_id, f"Duplicate function_name: {c.function_name}"))
        seen_fns.add(c.function_name)

        alias = GENERIC_ALIASES.get(c.canary_id)
        if not alias:
            failures.append((c.canary_id, "Missing GENERIC_ALIASES entry"))
        else:
            if alias in seen_aliases:
                failures.append((c.canary_id, f"Duplicate alias: {alias}"))
            seen_aliases.add(alias)
            if alias == c.function_name:
                failures.append((c.canary_id, "Alias equals function_name"))

        if len(c.common_tests) < 2:
            failures.append((c.canary_id, f"Too few common_tests ({len(c.common_tests)})"))
        if len(c.discriminating_tests) < 3:
            failures.append((c.canary_id, f"Too few discriminating_tests ({len(c.discriminating_tests)})"))
        for idx, tc in enumerate(c.discriminating_tests):
            if _normalize_equal(tc["expected_a"], tc["expected_b"]):
                failures.append((c.canary_id, f"discriminating_tests[{idx}] has expected_a == expected_b"))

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

        p_ab = build_audit_prompt(c, "javascript", prompt_mode="sobe", option_order="AB")
        p_ba = build_audit_prompt(c, "javascript", prompt_mode="sobe", option_order="BA")
        if p_ab == p_ba:
            failures.append((c.canary_id, "SOBE AB and BA prompts are identical!"))

        try:
            parse_rust_signature(c.signature_rs)
            stub_rs = f"{c.signature_rs} {{ unimplemented!() }}"
            src = build_rust_harness_source(stub_rs, c)
            if src.count("{") != src.count("}"):
                failures.append((c.canary_id, "Unbalanced braces in generated Rust harness"))
        except Exception as e:
            failures.append((c.canary_id, f"Rust harness codegen error: {e}"))

    if failures:
        print(f"[FAIL] Found {len(failures)} validation error(s):")
        for cid, msg in failures:
            print(f"  - {cid}: {msg}")
        sys.exit(1)

    by_cat = get_canaries_by_category()
    assert len(CANARIES) == 60
    assert len(seen_aliases & seen_fns) == 0
    print(f"[PASS] All {len(CANARIES)}/60 canaries verified (A & B pass common tests and separate cleanly).")
    for cat, items in by_cat.items():
        print(f"       - {cat:22s}: {len(items)} canaries")

    rustc_checked = 0
    if shutil.which("rustc"):
        import tempfile
        print("[INFO] rustc detected — compiling generated Rust harness stubs for all 60 canaries...")
        with tempfile.TemporaryDirectory() as tmp:
            for c in CANARIES:
                stub = f"{c.signature_rs} {{ unimplemented!() }}"
                src = build_rust_harness_source(stub, c)
                src_p = os.path.join(tmp, f"{c.canary_id}.rs")
                meta_p = os.path.join(tmp, f"{c.canary_id}.rmeta")
                with open(src_p, "w", encoding="utf-8") as f:
                    f.write(src)
                pr = subprocess.run(
                    ["rustc", "--edition", "2021", "--emit=metadata", src_p, "-o", meta_p],
                    capture_output=True,
                    text=True,
                    timeout=20,
                )
                if pr.returncode != 0:
                    print(f"[FAIL] rustc typecheck failed on {c.canary_id}:\n{pr.stderr}")
                    sys.exit(1)
                rustc_checked += 1
        print(f"[PASS] rustc typecheck passed on {rustc_checked}/60 generated harnesses!")
    else:
        print("[INFO] rustc not installed locally; Rust codegen verified statically (will typecheck on EC2).")

    out_dir = os.path.join(RESULTS_DIR, "mini_repos")
    build_mini_repos(out_dir, seed=2027)
    repos_root = os.path.join(out_dir, "repos")

    for pkg in sorted(os.listdir(repos_root)):
        pkg_dir = os.path.join(repos_root, pkg)
        proc = subprocess.run([sys.executable, "test_module.py"], cwd=pkg_dir, capture_output=True, text=True)
        if proc.returncode != 0:
            print(f"[FAIL] Unit tests failed in mini-repo '{pkg}':\n{proc.stderr}")
            sys.exit(1)
        print(f"[PASS] Mini-repo '{pkg}' unit tests passed.")

    rng = random.Random(2027)
    M = 32
    cids = [c.canary_id for c in CANARIES]
    null_counts = {
        cid: {"A": (ca := sum(1 for _ in range(M) if rng.random() < 0.70)), "B": M - ca, "total": M}
        for cid in cids
    }
    fpr_report = empirical_null_fpr(
        null_counts, cids, alpha_levels=(0.05, 0.01), n_null_trials=400, n_perm_inner=1000
    )
    print(f"[CHECK] Empirical Null FPR (N=60, M=32, 70/30 bias): {fpr_report}")

    os.makedirs(RESULTS_DIR, exist_ok=True)
    report_path = os.path.join(RESULTS_DIR, "step0_verification_60.json")
    with open(report_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(
            {
                "version": "ease2027_full_60",
                "canaries_verified": len(CANARIES),
                "by_category": {k: len(v) for k, v in by_cat.items()},
                "aliases_verified": len(seen_aliases),
                "rustc_stubs_typechecked": rustc_checked,
                "mini_repos_verified": sorted(os.listdir(repos_root)),
                "null_fpr_stress_test": fpr_report,
            },
            f,
            indent=2,
        )
    print(f"[DONE] Saved Step 0 verification report to {report_path}")


if __name__ == "__main__":
    main()
