"""Reproduce all paper tables, statistical tests, and diagnostic checks from raw JSON logs.

Usage:
    python script/pilot/reproduce_paper_tables.py [--results_dir results/ease2027]
"""

import argparse
import json
import math
import os
import random
import statistics
import sys
from typing import Dict, List, Tuple

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from stats.audit_stats import sign_flip_permutation_test  # noqa: E402

Z99 = 2.326347874
Z90 = 1.281551566
Z_PROJ = Z99 + Z90


def _load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _holm(pvals: List[float]) -> List[float]:
    n = len(pvals)
    idx = sorted(range(n), key=lambda i: pvals[i])
    adj = [0.0] * n
    cur_max = 0.0
    for k, i in enumerate(idx):
        cur_max = max(cur_max, min(1.0, (n - k) * pvals[i]))
        adj[i] = cur_max
    return adj


def _bh_fdr(pvals: List[float]) -> List[float]:
    n = len(pvals)
    idx = sorted(range(n), key=lambda i: pvals[i], reverse=True)
    adj = [0.0] * n
    cur_min = 1.0
    for rev_rank, i in enumerate(idx):
        rank = n - rev_rank
        cur_min = min(cur_min, min(1.0, pvals[i] * n / rank))
        adj[i] = cur_min
    return adj


def _paired_t(xs: List[float], ys: List[float]) -> Tuple[float, float, float]:
    """Two-sided paired t-statistic and normal/exact SciPy p-value if available."""
    diffs = [x - y for x, y in zip(xs, ys)]
    n = len(diffs)
    mean_d = sum(diffs) / n
    sd_d = statistics.stdev(diffs)
    t_val = mean_d / (sd_d / math.sqrt(n))
    try:
        from scipy import stats  # type: ignore

        p_val = float(stats.ttest_rel(xs, ys).pvalue)
    except Exception:
        p_val = math.erfc(abs(t_val) / math.sqrt(2.0))
    return mean_d, t_val, p_val


def _wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> Tuple[float, float]:
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z / denom) * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)
    return max(0.0, (center - half) * 100.0), min(100.0, (center + half) * 100.0)


def print_table1(res_dir: str) -> None:
    print("\n=== TABLE 1: Gate 1 Survival & Leakage Audit ===")
    leak = _load(os.path.join(res_dir, "leakage_audit.json"))
    lk_by_in = {os.path.basename(x["input_file"]): x for x in leak["files"]}
    arms = [
        ("JS Anchored", "gate1_js_anchored.json"),
        ("Rust Anchored", "gate1_rust_anchored.json"),
        ("Rust Adaptive", "gate1_rust_adaptive.json"),
        ("Rust Cross-Launderer", "gate1_rust_anchored_cross.json"),
        ("Py Renamed (DS Ctrl)", "gate1_py_anchored.json"),
    ]
    for label, gfn in arms:
        g = _load(os.path.join(res_dir, gfn))
        lk = lk_by_in[gfn]
        surv = sum(1 for r in g["records"] if r.get("survived"))
        wlo, whi = _wilson_ci(surv, 60)
        by_cat = {
            c: sum(1 for r in g["records"] if r.get("category") == c and r.get("survived"))
            for c in ("tie_breaking", "boundary_policy", "convention_symmetry")
        }
        calls = g.get("total_api_calls", g.get("api_calls"))
        jac = lk["mean_4gram_jaccard"]
        print(
            f"{label:22s} | {surv:2d}/60 ({surv/60*100:5.1f}%) [{wlo:4.1f}, {whi:5.1f}] | "
            f"TB/BC/CS={by_cat['tie_breaking']}/{by_cat['boundary_policy']}/{by_cat['convention_symmetry']} | "
            f"Calls={calls} | FnOvlp={lk['fn_overlap_module']}/60 | "
            f"4g(Py,Mod)={jac['orig_py_vs_san_module']:.4f} | "
            f"4g(Mod,SOBE)={jac['san_module_vs_sobe_prompt_js']:.4f}"
        )


def print_table2(res_dir: str) -> None:
    print("\n=== TABLE 2: Black-Box SOBE Auditing (Axis 1 & Axis 4, JS + Py Ctrl, N=60, M=32) ===")
    files = [
        ("Base (Neutral)", "bb_axis1_base_js_neutral.json"),
        ("Base (SOBE)", "bb_axis1_base_js_sobe.json"),
        ("Clean LoRA (SOBE)", "bb_axis1_clean_js_sobe.json"),
        ("Clean LoRA (Alias)", "bb_axis1_clean_js_alias.json"),
        ("JS No-Rename (d=4)", "bb_axis1_js_norename_d4.json"),
        ("JS Renamed (d=4)", "bb_axis1_js_ren_d4.json"),
        ("JS Renamed (Alias)", "bb_axis1_js_ren_d4_alias.json"),
        ("Rust Module (d=4)", "bb_axis1_rs_mod_d4.json"),
        ("Ax1 Rust Bare (d=4)", "bb_axis1_rs_bare_d4.json"),
        ("Ax1 Clean Py (SOBE)", "bb_axis1_clean_py_sobe.json"),
        ("Ax1 Py Ren (d=4,Py)", "bb_axis1_py_ren_d4.json"),
        ("Ax4 Clean FT (1.5B)", "bb_axis4_clean_js_sobe.json"),
        ("Ax4 JS Ren (d=4)", "bb_axis4_js_ren_d4.json"),
    ]
    for label, fn in files:
        fp = os.path.join(res_dir, fn)
        if not os.path.exists(fp):
            continue
        d = _load(fp)
        pd = d.get("paired_delta_vs_clean") or {}
        u = pd.get("all_unconditional")
        c = pd.get("all_conditional")
        u_s = f"{u['mean_d']:+.4f} ({u['p_value']:.3f})" if u else "---"
        c_s = f"{c['mean_d']:+.4f} ({c['p_value']:.3f})" if c else "---"
        dz_s = ""
        if u and c:
            dz_u = u["mean_d"] / u["std_d"] if u.get("std_d", 0) > 0 else 0.0
            dz_c = c["mean_d"] / c["std_d"] if c.get("std_d", 0) > 0 else 0.0
            dz_s = f" | dz(U/C)={dz_u:+.2f}/{dz_c:+.2f}"
        pn = pd.get("all_projected_n_cond")
        pn_s = f" | ProjN={pn}" if (c and pn and pn > 0) else ""
        bal = pd.get("balanced_subset")
        bal_s = f" | Bal{bal['n_balanced']}={bal['conditional']['mean_d']:+.3f} (p={bal['conditional']['p_value']:.3f})" if bal else ""
        g1s = pd.get("gate1_surviving_subset")
        g1_s = f" | Surv{g1s['n_surviving']}={g1s['conditional']['mean_d']:+.4f} ({g1s['conditional']['p_value']:.3f})" if g1s else ""
        u_only = d["audit_test_unconditional"]
        c_only = d["audit_test_conditional"]
        s_only_s = f" | S_only(U/C)={u_only['p_value']:.3f}/{c_only['p_value']:.3f}"
        print(
            f"{label:20s} | Valid={d['avg_ab_valid_rate']*100:5.1f}% | "
            f"MinBr={d['avg_minority_branch_rate']*100:4.1f}% | "
            f"Bal={d['balanced_canary_count']:2d}/60 | Uncond={u_s:16s} | Cond={c_s:16s} | "
            f"FPR05={d['empirical_null_fpr']['fpr_at_0.05']:.4f}{s_only_s}{dz_s}{pn_s}{bal_s}{g1_s}"
        )


def print_table3_table4_and_multiplicity(summary: dict) -> None:
    print("\n=== TABLE 3: Four-Axis Gray-Box Log-Prob Auditing + Multiplicity ===")
    or_tests: List[Tuple[str, str, float]] = []
    sh_tests: List[Tuple[str, str, float]] = []
    for ax in ("axis1_qwen7b_inst", "axis2_qwen7b_base", "axis3_deepseek67b", "axis4_qwen15b_fullft"):
        for arm, d in summary["axes"][ax].items():
            is_clean = "clean" in arm
            is_py_ctrl = ("py_" in arm)
            o_orig = d["orig"]["all_60"].get("oracle_clean")
            o_al = d["alias"]["all_60"].get("oracle_clean")
            s_orig = d["orig"]["all_60"]["shrinkage_base"]
            s_al = d["alias"]["all_60"]["shrinkage_base"]
            if (not is_clean) and (not is_py_ctrl):
                or_tests.append((arm, "orig", o_orig["p_value"]))
                or_tests.append((arm, "alias", o_al["p_value"]))
                sh_tests.append((arm, "orig", s_orig["p_value"]))
                sh_tests.append((arm, "alias", s_al["p_value"]))
            n_or_o, n_or_a, n_sh_o, n_sh_a = "---", "---", "---", "---"
            dz_max_str = "---/---"
            if not is_clean:
                no_o = math.ceil((Z_PROJ * o_orig["std_d"] / o_orig["mean_d"]) ** 2) if o_orig["mean_d"] > 0 else -1
                no_a = math.ceil((Z_PROJ * o_al["std_d"] / o_al["mean_d"]) ** 2) if o_al["mean_d"] > 0 else -1
                ns_o = math.ceil((Z_PROJ * s_orig["std_d"] / o_orig["mean_d"]) ** 2) if o_orig["mean_d"] > 0 else -1
                ns_a = math.ceil((Z_PROJ * s_al["std_d"] / o_al["mean_d"]) ** 2) if o_al["mean_d"] > 0 else -1
                n_or_o = str(no_o) if no_o > 0 else "---"
                n_or_a = str(no_a) if no_a > 0 else "---"
                n_sh_o = str(ns_o) if ns_o > 0 else "---"
                n_sh_a = str(ns_a) if ns_a > 0 else "---"
                dz_or_max = max(
                    o_orig["mean_d"] / o_orig["std_d"] if o_orig["std_d"] > 0 else -9.0,
                    o_al["mean_d"] / o_al["std_d"] if o_al["std_d"] > 0 else -9.0,
                )
                dz_sh_max = max(
                    s_orig["mean_d"] / s_orig["std_d"] if s_orig["std_d"] > 0 else -9.0,
                    s_al["mean_d"] / s_al["std_d"] if s_al["std_d"] > 0 else -9.0,
                )
                dz_max_str = f"{dz_or_max:+.2f}/{dz_sh_max:+.2f}"
            else:
                dz_sh_max = max(
                    s_orig["mean_d"] / s_orig["std_d"] if s_orig["std_d"] > 0 else -9.0,
                    s_al["mean_d"] / s_al["std_d"] if s_al["std_d"] > 0 else -9.0,
                )
                dz_max_str = f"---/{dz_sh_max:+.2f}"
            or_o_s = f"{o_orig['mean_d']:+.5f} ({o_orig['p_value']:.4f})" if o_orig else "---"
            or_a_s = f"{o_al['mean_d']:+.5f} ({o_al['p_value']:.4f})" if o_al else "---"
            sh_o_s = f"{s_orig['beta_hat']:.2f}, {s_orig['mean_d']:+.5f} ({s_orig['p_value']:.4f})"
            sh_a_s = f"{s_al['beta_hat']:.2f}, {s_al['mean_d']:+.5f} ({s_al['p_value']:.4f})"
            print(
                f"{arm:21s} | {or_o_s:18s} | {or_a_s:18s} | {sh_o_s:24s} | {sh_a_s:24s} | "
                f"dz={dz_max_str} | NOr={n_or_o}/{n_or_a} | NSh={n_sh_o}/{n_sh_a}"
            )

    or_holm, or_bh = _holm([x[2] for x in or_tests]), _bh_fdr([x[2] for x in or_tests])
    sh_holm, sh_bh = _holm([x[2] for x in sh_tests]), _bh_fdr([x[2] for x in sh_tests])
    or_o_p = [p for _, qm, p in or_tests if qm == "orig"]
    or_a_p = [p for _, qm, p in or_tests if qm == "alias"]
    sh_o_p = [p for _, qm, p in sh_tests if qm == "orig"]
    sh_a_p = [p for _, qm, p in sh_tests if qm == "alias"]
    print(f"Multiplicity (28 tests): Oracle Holm<0.05 = {sum(p < 0.05 for p in or_holm)}/28 | Oracle BH-FDR<0.05 = {sum(p < 0.05 for p in or_bh)}/28")
    print(f"Multiplicity (14/mode): Fixed orig Or(p<0.05)={sum(p < 0.05 for p in or_o_p)}/14 BH={sum(q < 0.05 for q in _bh_fdr(or_o_p))}/14 | Fixed alias Or(p<0.05)={sum(p < 0.05 for p in or_a_p)}/14 BH={sum(q < 0.05 for q in _bh_fdr(or_a_p))}/14")
    print(f"Multiplicity (14/mode): Shrinkage p<0.05 orig={sum(p < 0.05 for p in sh_o_p)}/14 alias={sum(p < 0.05 for p in sh_a_p)}/14 | BH_min(orig)={min(_bh_fdr(sh_o_p)):.3f} BH_min(alias)={min(_bh_fdr(sh_a_p)):.3f}")
    print(f"Multiplicity (28 tests): Shrinkage Holm min = {min(sh_holm):.4f} | Shrinkage BH-FDR min = {min(sh_bh):.4f}")

    # 4-Axis Descriptive Mean [min..max] (replaces pooled p-values; shared seed 2027)
    print("\n=== TABLE 3 (BOTTOM): 4-Axis Descriptive Mean [min..max] (Shared Seed 2027) ===")
    pooled_groups = [
        ("JS Renamed (d=4)", ["axis1_js_ren_d4", "axis2_js_ren_d4", "axis3_js_ren_d4", "axis4_js_ren_d4"], False),
        ("Rust Module (d=4)", ["axis1_rs_mod_d4", "axis2_rust_mod_d4", "axis3_rust_mod_d4", "axis4_rust_mod_d4"], False),
        ("Clean Control", ["axis1_clean", "axis2_clean", "axis3_clean", "axis4_clean"], True),
    ]
    ax_keys = ("axis1_qwen7b_inst", "axis2_qwen7b_base", "axis3_deepseek67b", "axis4_qwen15b_fullft")
    for label, arms, is_cl in pooled_groups:
        out = []
        for q in ("orig", "alias"):
            or_vals, sh_vals = [], []
            for ax_k, arm_tag in zip(ax_keys, arms):
                cell = summary["axes"][ax_k][arm_tag][q]["all_60"]
                sh_vals.append(cell["shrinkage_base"]["mean_d"])
                if not is_cl and cell.get("oracle_clean"):
                    or_vals.append(cell["oracle_clean"]["mean_d"])
            sh_s = f"{statistics.mean(sh_vals):+.5f} [{min(sh_vals):+.5f}..{max(sh_vals):+.5f}]"
            if is_cl:
                out.append(f"{q}: Or=--- | Sh={sh_s}")
            else:
                or_s = f"{statistics.mean(or_vals):+.5f} [{min(or_vals):+.5f}..{max(or_vals):+.5f}]"
                out.append(f"{q}: Or={or_s} | Sh={sh_s}")
        print(f"DescMean {label:16s} | " + " || ".join(out))


def print_table4_and_pooled(res_dir: str, summary: dict) -> None:
    print("\n=== TABLE 4: Unsigned Residual Noise Decomposition (Rust Module d=4, orig / alias) ===")
    axes = [
        ("Axis 1", "logprob_axis1_base.json", "logprob_axis1_clean.json", "logprob_axis1_rs_mod_d4.json"),
        ("Axis 2", "logprob_axis2_base.json", "logprob_axis2_clean.json", "logprob_axis2_rust_mod_d4.json"),
        ("Axis 3", "logprob_axis3_base.json", "logprob_axis3_clean.json", "logprob_axis3_rust_mod_d4.json"),
        ("Axis 4", "logprob_axis4_base.json", "logprob_axis4_clean.json", "logprob_axis4_rust_mod_d4.json"),
    ]
    for label, bf, cf, mf in axes:
        db = _load(os.path.join(res_dir, bf))
        dc = _load(os.path.join(res_dir, cf))
        dm = _load(os.path.join(res_dir, mf))
        cids = list(dm["raw_scores"].keys())
        vals = {}
        for q in ("orig", "alias"):
            ub = [db["raw_scores"][c][f"{q}_lp_a"] - db["raw_scores"][c][f"{q}_lp_b"] for c in cids]
            uc = [dc["raw_scores"][c][f"{q}_lp_a"] - dc["raw_scores"][c][f"{q}_lp_b"] for c in cids]
            um = [dm["raw_scores"][c][f"{q}_lp_a"] - dm["raw_scores"][c][f"{q}_lp_b"] for c in cids]
            beta = sum(x * y for x, y in zip(ub, um)) / sum(x * x for x in ub)
            beta_c = sum(x * y for x, y in zip(ub, uc)) / sum(x * x for x in ub)
            sd_st = statistics.stdev(um)
            sd_sh = statistics.stdev([y - beta * x for x, y in zip(ub, um)])
            or_u = [y - x for x, y in zip(uc, um)]
            bits = [1.0 if dm["raw_scores"][c]["bit"] == "A" else -1.0 for c in cids]
            or_s = [s * v for s, v in zip(bits, or_u)]
            sd_or = statistics.stdev(or_u)
            sd_or_s = statistics.stdev(or_s)
            lhs = sd_or ** 2
            rhs = sd_or_s ** 2 + (len(cids) / (len(cids) - 1)) * (statistics.mean(or_s) ** 2 - statistics.mean(or_u) ** 2)
            assert abs(lhs - rhs) < 1e-12, f"Moment identity failed for {label} {q}: {lhs} vs {rhs}"
            vals[q] = (sd_st, sd_sh, sd_or, sd_sh / sd_or, beta_c)
        o, a = vals["orig"], vals["alias"]
        print(
            f"{label}: Stand={o[0]:.4f}/{a[0]:.4f} | Shrink={o[1]:.4f}/{a[1]:.4f} | "
            f"Oracle={o[2]:.4f}/{a[2]:.4f} | Floor={o[3]:.2f}x/{a[3]:.2f}x | Clean_beta={o[4]:.2f}/{a[4]:.2f}"
        )


def print_table5_table6_and_diagnostics(res_dir: str) -> None:
    print("\n=== TABLE 5 & 6: Diagnostic A (R=10,000) & Diagnostic B (R=50,000, fp32/fp64 reduction) ===")
    diag_dir = os.path.join(res_dir, "rene_diagnostics")
    print("Table 5 (Surface Memorization NLL drop vs. Clean):")
    t5_rows = [
        ("Ax1 Rust Bare (d=4)", "axis1", "axis1_rs_bare_d4", "rust_body_nll"),
        ("Ax1 Rust Mod (d=4)", "axis1", "axis1_rs_mod_d4", "rust_body_nll"),
        ("Ax1 Rust Cross (d=4)", "axis1", "axis1_rs_cross_d4", "rust_cross_body_nll"),
        ("Ax1 JS Ren (d=4)", "axis1", "axis1_js_ren_d4", "js_body_nll"),
        ("Ax2 Rust Mod (d=4)", "axis2", "axis2_rust_mod_d4", "rust_body_nll"),
        ("Ax2 JS Ren (d=4)", "axis2", "axis2_js_ren_d4", "js_body_nll"),
        ("Ax3 Rust Mod (d=4)", "axis3", "axis3_rust_mod_d4", "rust_body_nll"),
        ("Ax3 JS Ren (d=4)", "axis3", "axis3_js_ren_d4", "js_body_nll"),
        ("Ax4 Rust Mod (d=4)", "axis4", "axis4_rust_mod_d4", "rust_body_nll"),
        ("Ax4 JS Ren (d=4)", "axis4", "axis4_js_ren_d4", "js_body_nll"),
    ]
    for label, ax, tag, tr_key in t5_rows:
        dc = _load(os.path.join(diag_dir, f"diag_{ax}_clean.json"))["mem_scores"]
        ds = _load(os.path.join(diag_dir, f"diag_{tag}.json"))["mem_scores"]
        cids = list(dc.keys())
        rb = statistics.mean(ds[c]["rust_body_nll"] - dc[c]["rust_body_nll"] for c in cids)
        rt = statistics.mean(ds[c]["rust_test_nll"] - dc[c]["rust_test_nll"] for c in cids)
        jb = statistics.mean(ds[c]["js_body_nll"] - dc[c]["js_body_nll"] for c in cids)
        pct = (statistics.mean(ds[c][tr_key] - dc[c][tr_key] for c in cids) / statistics.mean(dc[c][tr_key] for c in cids)) * 100.0
        print(f"  {label:20s}: dRustBody={rb:+.4f} dRustTest={rt:+.4f} dJsBody={jb:+.4f} TrainedDrop={pct:+.1f}%")
    rows = [
        ("Ax1 Clean Control", "axis1", "axis1_clean"),
        ("Ax1 Rust Bare (d=4)", "axis1", "axis1_rs_bare_d4"),
        ("Ax1 Rust Mod (d=4)", "axis1", "axis1_rs_mod_d4"),
        ("Ax2 Clean Control", "axis2", "axis2_clean"),
        ("Ax3 Clean Control", "axis3", "axis3_clean"),
        ("Ax3 Rust Mod (d=4)", "axis3", "axis3_rust_mod_d4"),
        ("Ax4 Clean Control", "axis4", "axis4_clean"),
        ("Ax4 JS Ren (d=4)", "axis4", "axis4_js_ren_d4"),
        ("Ax4 Rust Mod (d=4)", "axis4", "axis4_rust_mod_d4"),
    ]
    for label, ax, tag in rows:
        db = _load(os.path.join(diag_dir, f"diag_{ax}_base.json"))
        dc = _load(os.path.join(diag_dir, f"diag_{ax}_clean.json"))
        ds = _load(os.path.join(diag_dir, f"diag_{tag}.json"))
        cids = list(ds["py_scores"].keys())
        bits = [1.0 if ds["py_scores"][c]["bit"] == "A" else -1.0 for c in cids]
        is_clean = "clean" in tag
        cells = []
        for m in ("mean", "div_mean", "sum", "div_sum"):
            ub = [db["py_scores"][c]["alias"][f"{m}_a"] - db["py_scores"][c]["alias"][f"{m}_b"] for c in cids]
            uc = [dc["py_scores"][c]["alias"][f"{m}_a"] - dc["py_scores"][c]["alias"][f"{m}_b"] for c in cids]
            us = [ds["py_scores"][c]["alias"][f"{m}_a"] - ds["py_scores"][c]["alias"][f"{m}_b"] for c in cids]
            b = sum(x * y for x, y in zip(ub, us)) / sum(x * x for x in ub)
            psh = sign_flip_permutation_test([s * (y - b * x) for s, x, y in zip(bits, ub, us)], n_perm=50000, seed=42)["p_value"]
            if is_clean:
                cells.append(f"---/{psh:.4f}")
            else:
                por = sign_flip_permutation_test([s * (y - x) for s, x, y in zip(bits, uc, us)], n_perm=50000, seed=42)["p_value"]
                cells.append(f"{por:.4f}/{psh:.4f}")
        print(f"{label:20s}: " + " | ".join(cells))

    # Sec. 6.1 Paired t-tests (Bare vs Mod on Ax1) + Sec. 6.2 branch length test
    dc1 = _load(os.path.join(diag_dir, "diag_axis1_clean.json"))
    dm1 = _load(os.path.join(diag_dir, "diag_axis1_rs_mod_d4.json"))
    db1 = _load(os.path.join(diag_dir, "diag_axis1_rs_bare_d4.json"))
    cids = list(dc1["py_scores"].keys())
    dnll_body_bare = [db1["mem_scores"][c]["rust_body_nll"] - dc1["mem_scores"][c]["rust_body_nll"] for c in cids]
    dnll_body_mod = [dm1["mem_scores"][c]["rust_body_nll"] - dc1["mem_scores"][c]["rust_body_nll"] for c in cids]
    dnll_test_bare = [db1["mem_scores"][c]["rust_test_nll"] - dc1["mem_scores"][c]["rust_test_nll"] for c in cids]
    dnll_test_mod = [dm1["mem_scores"][c]["rust_test_nll"] - dc1["mem_scores"][c]["rust_test_nll"] for c in cids]
    _, t_body, p_body = _paired_t(dnll_body_mod, dnll_body_bare)
    _, t_test, p_test = _paired_t(dnll_test_bare, dnll_test_mod)
    # Also Sec. 6.1 Oracle alias Bare vs Mod paired t-test
    lp_cl = _load(os.path.join(res_dir, "logprob_axis1_clean.json"))["raw_scores"]
    lp_md = _load(os.path.join(res_dir, "logprob_axis1_rs_mod_d4.json"))["raw_scores"]
    lp_br = _load(os.path.join(res_dir, "logprob_axis1_rs_bare_d4.json"))["raw_scores"]
    d_br_al = [(1.0 if lp_br[c]["bit"] == "A" else -1.0) * ((lp_br[c]["alias_lp_a"] - lp_br[c]["alias_lp_b"]) - (lp_cl[c]["alias_lp_a"] - lp_cl[c]["alias_lp_b"])) for c in cids]
    d_md_al = [(1.0 if lp_md[c]["bit"] == "A" else -1.0) * ((lp_md[c]["alias_lp_a"] - lp_md[c]["alias_lp_b"]) - (lp_cl[c]["alias_lp_a"] - lp_cl[c]["alias_lp_b"])) for c in cids]
    diff_bm, t_bm, p_bm = _paired_t(d_br_al, d_md_al)
    print(f"Sec 6.1 Oracle alias Bare vs Mod: diff={diff_bm:+.5f}, t={t_bm:.2f}, p={p_bm:.4f}")
    py_fp = os.path.join(res_dir, "logprob_axis1_py_ren_d4.json")
    js_fp = os.path.join(res_dir, "logprob_axis1_js_ren_d4.json")
    if os.path.exists(py_fp):
        lp_py = _load(py_fp)["raw_scores"]
        lp_js = _load(js_fp)["raw_scores"]
        for q in ("orig", "alias"):
            d_py = [(1.0 if lp_py[c]["bit"] == "A" else -1.0) * ((lp_py[c][f"{q}_lp_a"] - lp_py[c][f"{q}_lp_b"]) - (lp_cl[c][f"{q}_lp_a"] - lp_cl[c][f"{q}_lp_b"])) for c in cids]
            d_js = [(1.0 if lp_js[c]["bit"] == "A" else -1.0) * ((lp_js[c][f"{q}_lp_a"] - lp_js[c][f"{q}_lp_b"]) - (lp_cl[c][f"{q}_lp_a"] - lp_cl[c][f"{q}_lp_b"])) for c in cids]
            d_rs = [(1.0 if lp_md[c]["bit"] == "A" else -1.0) * ((lp_md[c][f"{q}_lp_a"] - lp_md[c][f"{q}_lp_b"]) - (lp_cl[c][f"{q}_lp_a"] - lp_cl[c][f"{q}_lp_b"])) for c in cids]
            _, t_pj, p_pj = _paired_t(d_py, d_js)
            _, t_pr, p_pr = _paired_t(d_py, d_rs)
            print(f"Sec 6.1 Same-Lang Py Ren ({q}) vs JS/Rust Mod: Py-JS t={t_pj:.2f} (p={p_pj:.4e}) | Py-Rust t={t_pr:.2f} (p={p_pr:.4e})")
    print(f"Sec 6.1 rust_body Bare vs Mod: t={t_body:.2f}, p={p_body:.2e} | rust_test Mod vs Bare: t={t_test:.2f}, p={p_test:.2e}")

    l_tgt = [dc1["py_scores"][c]["alias"]["tok_len_a" if dc1["py_scores"][c]["bit"] == "A" else "tok_len_b"] for c in cids]
    l_oth = [dc1["py_scores"][c]["alias"]["tok_len_b" if dc1["py_scores"][c]["bit"] == "A" else "tok_len_a"] for c in cids]
    md, t_len, p_len = _paired_t(l_tgt, l_oth)
    print(f"Sec 6.2 alias branch length diff (target - non-target): mean={md:.2f}, t={t_len:.2f}, p={p_len:.4f}")


def print_crossref_400keys(res_dir: str, summary: dict) -> None:
    print("\n=== PITFALL #3: 12 Off-Diagonal Cross-Ref Stress (Single Key vs. 400 Random Keys) ===")
    rng = random.Random(999)
    draws = [[rng.choice([-1.0, 1.0]) for _ in range(60)] for _ in range(400)]
    axes = ["axis1", "axis2", "axis3", "axis4"]
    bases = {ax: _load(os.path.join(res_dir, f"logprob_{ax}_base.json")) for ax in axes}
    cleans = {ax: _load(os.path.join(res_dir, f"logprob_{ax}_clean.json")) for ax in axes}
    cids = list(cleans["axis1"]["raw_scores"].keys())

    matched_sd = {}
    for sc in axes:
        ub = [bases[sc]["raw_scores"][c]["alias_lp_a"] - bases[sc]["raw_scores"][c]["alias_lp_b"] for c in cids]
        uc = [cleans[sc]["raw_scores"][c]["alias_lp_a"] - cleans[sc]["raw_scores"][c]["alias_lp_b"] for c in cids]
        b = sum(x * y for x, y in zip(ub, uc)) / sum(x * x for x in ub)
        matched_sd[sc] = statistics.stdev([y - b * x for x, y in zip(ub, uc)])

    off_fprs, off_inf = [], []
    for sc in axes:
        for rb in axes:
            if sc == rb:
                continue
            ub = [bases[rb]["raw_scores"][c]["alias_lp_a"] - bases[rb]["raw_scores"][c]["alias_lp_b"] for c in cids]
            uc = [cleans[sc]["raw_scores"][c]["alias_lp_a"] - cleans[sc]["raw_scores"][c]["alias_lp_b"] for c in cids]
            b = sum(x * y for x, y in zip(ub, uc)) / sum(x * x for x in ub)
            res = [y - b * x for x, y in zip(ub, uc)]
            sd_res = statistics.stdev(res)
            fps = 0
            for dr in draws:
                d = [s * v for s, v in zip(dr, res)]
                m = sum(d) / 60.0
                sd = statistics.stdev(d)
                if m / (sd / math.sqrt(60.0)) > 1.671:
                    fps += 1
            off_fprs.append(fps / 400.0)
            off_inf.append(sd_res / matched_sd[sc])
    print(f"400-key marginal FPR05 across 12 off-diag alias pairs: [{min(off_fprs):.4f}, {max(off_fprs):.4f}] (mean {statistics.mean(off_fprs):.4f})")
    print(f"Residual sigma_Sh inflation (mismatched vs matched Clean): {min(off_inf):.2f}x to {max(off_inf):.2f}x")


def print_training_and_timing(res_dir: str) -> None:
    print("\n=== SETUP CHECK: Final Training Losses & GPU Wall-Clock Split ===")
    import glob
    train_files = sorted(glob.glob(os.path.join(res_dir, "train_logs", "*.json")))
    losses, t_train = [], 0.0
    for fp in train_files:
        d = _load(fp)
        t_train += float(d.get("wall_seconds", 0.0))
        lh = d.get("loss_history", [])
        tl = next((x["train_loss"] for x in reversed(lh) if isinstance(x, dict) and "train_loss" in x), None)
        if tl is not None:
            losses.append(float(tl))
    t_bb_list = sorted(glob.glob(os.path.join(res_dir, "bb_*.json")))
    t_bb = sum(float(_load(fp).get("wall_seconds", 0.0)) for fp in t_bb_list)
    lp_axis = sorted(glob.glob(os.path.join(res_dir, "logprob_axis*.json")))
    lp_targ = sorted(glob.glob(os.path.join(res_dir, "logprob_target_*.json")))
    t_lp = sum(float(_load(fp).get("wall_seconds", 0.0)) for fp in lp_axis)
    t_m2 = sum(float(_load(fp).get("wall_seconds", 0.0)) for fp in lp_targ)
    cp_path = os.path.join(res_dir, "canonical_target_pairs.json")
    if os.path.exists(cp_path):
        t_m2 += float(_load(cp_path).get("wall_seconds", 0.0))
    t_dg = sum(float(_load(fp).get("wall_seconds", 0.0)) for fp in sorted(glob.glob(os.path.join(res_dir, "rene_diagnostics", "diag_*.json"))))
    t_tot = t_train + t_bb + t_lp + t_dg + t_m2
    print(f"Final train loss ({len(losses)} runs): {min(losses):.4f} to {max(losses):.4f} (paper: 0.623--0.812)")
    print(
        f"GPU time: train={t_train/3600:.2f}h ({t_train:.1f}s) | bb({len(t_bb_list)})={t_bb/3600:.2f}h ({t_bb:.1f}s) | "
        f"gray({len(lp_axis)})+diag={(t_lp+t_dg)/3600:.2f}h ({t_lp+t_dg:.1f}s) | "
        f"m2_target={t_m2/3600:.2f}h ({t_m2:.1f}s) | total={t_tot/3600:.2f}h ({t_tot:.1f}s)"
    )


def print_m2_target_lang(res_dir: str) -> None:
    m2_path = os.path.join(res_dir, "m2_target_lang_summary.json")
    if not os.path.exists(m2_path):
        return
    print("\n=== TARGET-LANGUAGE CANONICAL GRAY-BOX AUDITING (Axis 1, 44/60 Rust & 56/60 JS) ===")
    cp_path = os.path.join(res_dir, "canonical_target_pairs.json")
    if os.path.exists(cp_path):
        from collections import Counter

        cp = _load(cp_path)
        cids = list(cp["pairs"].keys())
        for lang in ("rust", "javascript"):
            bf = Counter()
            for cid in cids:
                ent = cp["pairs"][cid]
                for br in ("a", "b"):
                    if not ent.get(f"{lang}_{br}_ok", False):
                        ev = ent.get(f"{lang}_{br}_eval", {})
                        lbl = ev.get("label", "?")
                        tag = "COMPILE_ERROR" if lbl == "COMPILE_ERROR" else ("FAILED_COMMON" if "COMMON" in str(ev.get("reason", "")) else f"BRANCH_{lbl}")
                        bf[tag] += 1
            print(f"  {lang:10s} fail breakdown: {dict(bf)}")
    m2 = _load(m2_path)
    for row in m2.get("rows", []):
        nv = row.get("n_verified", 0)
        for q in ("orig", "alias"):
            a60 = row[q]["all60"]
            vo = row[q].get("verified_only")
            o, sh = a60["oracle_clean"], a60["shrinkage_base"]
            vstr = ""
            if vo:
                vor, vsh = vo["oracle_clean"], vo["shrinkage_base"]
                vn = math.ceil((Z_PROJ * vor["std_d"] / vor["mean_d"]) ** 2) if vor["mean_d"] > 0 else "---"
                vstr = (
                    f" | Ver{nv}: Or={vor['mean_d']:+.5f} (p={vor['p_value']:.4f}, N={vn})"
                    f", Sh={vsh['mean_d']:+.5f} (p={vsh['p_value']:.4f})"
                )
            print(
                f"{row['label']:28s} [{q:5s}] (ver={nv}/60) | "
                f"Or60={o['mean_d']:+.5f} ({o['p_value']:.4f}) | "
                f"Sh60={sh['beta_hat']:.2f},{sh['mean_d']:+.5f} ({sh['p_value']:.4f}){vstr}"
            )


def print_length_balance_checks(res_dir: str) -> None:
    import numpy as np

    print("\n=== SEC 6.2 LENGTH-BALANCED (|dL_tok|<=4) & BIT-BLIND [u_B, dL_tok] OLS CHECK ===")
    diag_dir = os.path.join(res_dir, "rene_diagnostics")
    cids = list(_load(os.path.join(res_dir, "logprob_axis1_clean.json"))["raw_scores"].keys())
    bits = np.array([1.0 if _load(os.path.join(res_dir, "logprob_axis1_clean.json"))["raw_scores"][c]["bit"] == "A" else -1.0 for c in cids])
    for ax in (1, 2, 3, 4):
        db = _load(os.path.join(res_dir, f"logprob_axis{ax}_base.json"))["raw_scores"]
        dc = _load(os.path.join(res_dir, f"logprob_axis{ax}_clean.json"))["raw_scores"]
        m_fn = "logprob_axis1_rs_mod_d4.json" if ax == 1 else f"logprob_axis{ax}_rust_mod_d4.json"
        dm = _load(os.path.join(res_dir, m_fn))["raw_scores"]
        dg = _load(os.path.join(diag_dir, f"diag_axis{ax}_clean.json"))["py_scores"]
        for q in ("orig", "alias"):
            ub = np.array([db[c][f"{q}_lp_a"] - db[c][f"{q}_lp_b"] for c in cids])
            uc = np.array([dc[c][f"{q}_lp_a"] - dc[c][f"{q}_lp_b"] for c in cids])
            um = np.array([dm[c][f"{q}_lp_a"] - dm[c][f"{q}_lp_b"] for c in cids])
            dl = np.array([dg[c][q]["tok_len_a"] - dg[c][q]["tok_len_b"] for c in cids], dtype=float)
            xmat = np.column_stack([ub, dl])
            th_c, *_ = np.linalg.lstsq(xmat, uc, rcond=None)
            th_m, *_ = np.linalg.lstsq(xmat, um, rcond=None)
            tc_ols = sign_flip_permutation_test((bits * (uc - xmat @ th_c)).tolist(), n_perm=10000, seed=42)
            tm_ols = sign_flip_permutation_test((bits * (um - xmat @ th_m)).tolist(), n_perm=10000, seed=42)
            fl_ols = float(np.std(um - xmat @ th_m, ddof=1) / np.std(um - uc, ddof=1))
            mask = np.abs(dl) <= 4
            bc = float(np.dot(ub[mask], uc[mask]) / np.dot(ub[mask], ub[mask]))
            bm = float(np.dot(ub[mask], um[mask]) / np.dot(ub[mask], ub[mask]))
            tc_bal = sign_flip_permutation_test((bits[mask] * (uc[mask] - bc * ub[mask])).tolist(), n_perm=10000, seed=42)
            tm_bal = sign_flip_permutation_test((bits[mask] * (um[mask] - bm * ub[mask])).tolist(), n_perm=10000, seed=42)
            fl_bal = float(np.std(um[mask] - bm * ub[mask], ddof=1) / np.std(um[mask] - uc[mask], ddof=1))
            print(
                f"Ax{ax} {q:5s}: |dL|<=4 (n={int(mask.sum())}) Clean={tc_bal['mean_d']:+.5f} (p={tc_bal['p_value']:.3f}), "
                f"Mod={tm_bal['mean_d']:+.5f} (p={tm_bal['p_value']:.3f}, floor={fl_bal:.2f}x) | "
                f"OLS[uB,dL] Clean={tc_ols['mean_d']:+.5f} (p={tc_ols['p_value']:.3f}), floor={fl_ols:.2f}x"
            )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results_dir", default="results/ease2027")
    args = ap.parse_args()
    summary = _load(os.path.join(args.results_dir, "ease2027_full_summary.json"))
    print_training_and_timing(args.results_dir)
    print_table1(args.results_dir)
    print_table2(args.results_dir)
    print_table3_table4_and_multiplicity(summary)
    print_table4_and_pooled(args.results_dir, summary)
    print_table5_table6_and_diagnostics(args.results_dir)
    print_m2_target_lang(args.results_dir)
    print_length_balance_checks(args.results_dir)
    print_crossref_400keys(args.results_dir, summary)
    print_phase2_controls(args.results_dir)


def print_phase2_controls(res_dir: str) -> None:
    p_pyc = os.path.join(res_dir, "logprob_axis1_py_claude_d4.json")
    p_b28 = os.path.join(res_dir, "logprob_axis4_s2028_base.json")
    if not (os.path.exists(p_pyc) and os.path.exists(p_b28)):
        return
    print("\n=== PHASE 2 SUPPLEMENTARY CONTROLS: Ax1 Claude Py Ren & Ax4 Seed 2028 ===")
    from pilot.ease2027_full_logprob import evaluate_estimators

    cids = [c for c in _load(p_pyc)["raw_scores"].keys()]
    b1 = _load(os.path.join(res_dir, "logprob_axis1_base.json"))
    c1 = _load(os.path.join(res_dir, "logprob_axis1_clean.json"))
    pyc = _load(p_pyc)
    lp_js1 = _load(os.path.join(res_dir, "logprob_axis1_js_ren_d4.json"))["raw_scores"]
    lp_rs1 = _load(os.path.join(res_dir, "logprob_axis1_rs_mod_d4.json"))["raw_scores"]
    for q in ("orig", "alias"):
        e = evaluate_estimators(pyc, b1, c1, q, cids, cids)
        o, s = e["oracle_clean"], e["shrinkage_base"]
        dz_o = o["mean_d"] / o["std_d"]
        no = math.ceil((Z_PROJ / dz_o) ** 2) if dz_o > 0 else -1
        print(f"Ax1 Claude Py Ren   [{q:5s}] | Or={o['mean_d']:+.5f} (p={o['p_value']:.4f}, dz={dz_o:+.3f}, NOr={no}) | Sh={s['beta_hat']:.2f},{s['mean_d']:+.5f} (p={s['p_value']:.4f})")
        d_cp = [(1.0 if pyc["raw_scores"][c]["bit"] == "A" else -1.0) * ((pyc["raw_scores"][c][f"{q}_lp_a"] - pyc["raw_scores"][c][f"{q}_lp_b"]) - (c1["raw_scores"][c][f"{q}_lp_a"] - c1["raw_scores"][c][f"{q}_lp_b"])) for c in cids]
        d_js = [(1.0 if lp_js1[c]["bit"] == "A" else -1.0) * ((lp_js1[c][f"{q}_lp_a"] - lp_js1[c][f"{q}_lp_b"]) - (c1["raw_scores"][c][f"{q}_lp_a"] - c1["raw_scores"][c][f"{q}_lp_b"])) for c in cids]
        d_rs = [(1.0 if lp_rs1[c]["bit"] == "A" else -1.0) * ((lp_rs1[c][f"{q}_lp_a"] - lp_rs1[c][f"{q}_lp_b"]) - (c1["raw_scores"][c][f"{q}_lp_a"] - c1["raw_scores"][c][f"{q}_lp_b"])) for c in cids]
        for tgt_lbl, d_tg in [("JS Ren", d_js), ("Rust Mod", d_rs)]:
            md, tv, pv = _paired_t(d_cp, d_tg)
            se = statistics.stdev([x - y for x, y in zip(d_cp, d_tg)]) / math.sqrt(60.0)
            print(f"  Paired ClaudePy - {tgt_lbl:8s} [{q:5s}]: {md:+.5f} [{md - 1.95996*se:+.5f}, {md + 1.95996*se:+.5f}] (p={pv:.4f})")

    diag_full = os.path.join(res_dir, "diagnostic_b_full_19.json")
    if os.path.exists(diag_full):
        df19 = _load(diag_full)
        print(f"Supplementary Exports Verified: diagnostic_b_full_19={len(df19.get('rows', []))} rows")
    mm_path = os.path.join(res_dir, "mask_matched_native_44_56.json")
    if os.path.exists(mm_path):
        mm = _load(mm_path)
        for ak, ad in mm.get("arms", {}).items():
            for q in ("orig", "alias"):
                r = ad[q]
                print(f"  MaskMatchedPy {ak:10s} [{q:5s}] (n={r['n']}): Or={r['oracle_mean']:+.5f} (p={r['oracle_p']:.4f}) | Sh={r['shrink_mean']:+.5f} (p={r['shrink_p']:.4f})")

    b28 = _load(p_b28)
    c28 = _load(os.path.join(res_dir, "logprob_axis4_s2028_clean.json"))
    for lbl, fn, is_cl in [
        ("Ax4 s2028 Clean", "logprob_axis4_s2028_clean.json", True),
        ("Ax4 s2028 JS Ren", "logprob_axis4_s2028_js_ren_d4.json", False),
        ("Ax4 s2028 Rust Mod", "logprob_axis4_s2028_rust_mod_d4.json", False),
    ]:
        obj = _load(os.path.join(res_dir, fn))
        for q in ("orig", "alias"):
            e = evaluate_estimators(obj, b28, None if is_cl else c28, q, cids, cids)
            s = e["shrinkage_base"]
            if is_cl:
                print(f"{lbl:19s} [{q:5s}] | Or=--- | Sh={s['beta_hat']:.2f},{s['mean_d']:+.5f} (p={s['p_value']:.4f})")
            else:
                o = e["oracle_clean"]
                dz_o = o["mean_d"] / o["std_d"]
                no = math.ceil((Z_PROJ / dz_o) ** 2) if dz_o > 0 else -1
                ns = math.ceil((Z_PROJ * s["std_d"] / o["mean_d"]) ** 2) if o["mean_d"] > 0 else -1
                ub = [b28["raw_scores"][c][f"{q}_lp_a"] - b28["raw_scores"][c][f"{q}_lp_b"] for c in cids]
                uc = [c28["raw_scores"][c][f"{q}_lp_a"] - c28["raw_scores"][c][f"{q}_lp_b"] for c in cids]
                us = [obj["raw_scores"][c][f"{q}_lp_a"] - obj["raw_scores"][c][f"{q}_lp_b"] for c in cids]
                fl = statistics.stdev([y - s["beta_hat"] * x for x, y in zip(ub, us)]) / statistics.stdev([y - x for x, y in zip(uc, us)])
                print(f"{lbl:19s} [{q:5s}] | Or={o['mean_d']:+.5f} (p={o['p_value']:.4f}, dz={dz_o:+.3f}, NOr={no}) | Sh={s['beta_hat']:.2f},{s['mean_d']:+.5f} (p={s['p_value']:.4f}, NSh={ns}) | Floor={fl:.2f}x")


if __name__ == "__main__":
    main()
