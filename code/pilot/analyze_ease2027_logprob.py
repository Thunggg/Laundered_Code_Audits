"""
EASE 2027 Cross-Reference Log-Prob Analysis & Placebo Split Evaluator.

Evaluates every available log-prob probe JSON (`clean`, `norename`, `renamed`,
`rust_mod_d4`, `rust_mod_d1`, `rust_bare_d4`) against BOTH:
  - Reference A: Clean LoRA (`results/pilot/ease_pos_logprob_clean.json`)
  - Reference B: Public Base 7B (`results/pilot/ease_pos_logprob_base.json`)

For each `(checkpoint, reference, query_name in [orig, alias])`, computes:
  1. All 20 canaries: mean_delta_lp, std, p_value, proj_N(90%@0.01)
  2. Gate-1 Surviving subset (n=17 JS / n=11 Rust): mean_delta_lp, p_value, proj_N
  3. Gate-1 Failed Placebo subset (n=3 JS / n=9 Rust): mean_delta_lp, p_value
  4. Pearson correlation r between Suspect and Reference margins (plus raw A/B log-probs)

Saves `results/pilot/ease2027_logprob_final_check.md` and `.json`.
"""

import json
import math
import os
import sys
from typing import Dict, List, Optional, Tuple

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES
from stats.audit_stats import sign_flip_permutation_test, project_required_canaries


def _load_json(name: str) -> Optional[Dict]:
    p = os.path.join(RESULTS_DIR, name)
    if not os.path.exists(p):
        return None
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def _pearson_r(xs: List[float], ys: List[float]) -> float:
    n = len(xs)
    if n < 2 or len(ys) != n:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx <= 1e-12 or dy <= 1e-12:
        return 0.0
    return round(num / (dx * dy), 6)


def _subset_eval(
    susp_margins: Dict[str, float],
    ref_margins: Dict[str, float],
    ids: List[str],
) -> Dict[str, float]:
    deltas = [susp_margins[c] - ref_margins[c] for c in ids]
    res = sign_flip_permutation_test(deltas)
    res["proj_n_90_01"] = project_required_canaries(res["mean_d"], res["std_d"])
    return res


def _raw_ab_list(obj: Dict, query_name: str, ids: List[str]) -> List[float]:
    raw = obj.get("raw_scores", {})
    vals: List[float] = []
    k_a = f"{query_name}_lp_a"
    k_b = f"{query_name}_lp_b"
    for c in ids:
        rec = raw.get(c, {})
        vals.append(float(rec.get(k_a, 0.0)))
        vals.append(float(rec.get(k_b, 0.0)))
    return vals


def evaluate_pair(
    ckpt_label: str,
    ckpt_obj: Dict,
    ref_label: str,
    ref_obj: Dict,
    query_name: str,
    cids: List[str],
    surv_ids: Optional[List[str]],
    fail_ids: Optional[List[str]],
) -> Dict[str, object]:
    m_key = "per_canary_margin_orig" if query_name == "orig" else "per_canary_margin_alias"
    susp_m = ckpt_obj[m_key]
    ref_m = ref_obj[m_key]

    all_res = _subset_eval(susp_m, ref_m, cids)
    surv_res = _subset_eval(susp_m, ref_m, surv_ids) if surv_ids else None
    fail_res = _subset_eval(susp_m, ref_m, fail_ids) if fail_ids else None

    r_margin = _pearson_r([susp_m[c] for c in cids], [ref_m[c] for c in cids])
    r_raw = _pearson_r(_raw_ab_list(ckpt_obj, query_name, cids), _raw_ab_list(ref_obj, query_name, cids))

    return {
        "checkpoint": ckpt_label,
        "reference": ref_label,
        "query_name": query_name,
        "all_20": all_res,
        "gate1_surviving": surv_res,
        "gate1_placebo_failed": fail_res,
        "pearson_r_margin": r_margin,
        "pearson_r_raw_ab": r_raw,
    }


def main() -> None:
    cids = [c.canary_id for c in CANARIES]

    g1_js = _load_json("gate1_js_anchored.json")
    g1_rs = _load_json("gate1_rust_anchored.json")
    if not g1_js or not g1_rs:
        raise FileNotFoundError("Both gate1_js_anchored.json and gate1_rust_anchored.json are required.")

    js_surv = [r["canary_id"] for r in g1_js["records"] if r.get("survived")]
    js_fail = [r["canary_id"] for r in g1_js["records"] if not r.get("survived")]
    rs_surv = [r["canary_id"] for r in g1_rs["records"] if r.get("survived")]
    rs_fail = [r["canary_id"] for r in g1_rs["records"] if not r.get("survived")]

    ref_clean = _load_json("ease_pos_logprob_clean.json")
    ref_base = _load_json("ease_pos_logprob_base.json")
    if not ref_clean or not ref_base:
        raise FileNotFoundError("Both ease_pos_logprob_clean.json and ease_pos_logprob_base.json are required.")

    # (label, filename, gate1_family)
    checkpoints: List[Tuple[str, str, Optional[str]]] = [
        ("Clean LoRA (Neg Ctrl)", "ease_pos_logprob_clean.json", None),
        ("JS No-Rename (d=4)", "ease_pos_logprob_norename.json", "js"),
        ("JS Renamed 0-hop (d=4)", "ease_pos_logprob_renamed.json", "js"),
        ("Rust Module 2-hop (d=4)", "ease_pos_logprob_rust_mod_d4.json", "rust"),
        ("Rust Module 2-hop (d=1)", "ease_pos_logprob_rust_mod_d1.json", "rust"),
        ("Rust Bare 2-hop (d=4)", "ease_pos_logprob_rust_bare_d4.json", "rust"),
    ]

    refs: List[Tuple[str, Dict]] = [
        ("Clean LoRA", ref_clean),
        ("Base 7B", ref_base),
    ]

    results: List[Dict[str, object]] = []
    md_lines: List[str] = [
        "# EASE 2027 White-Box Log-Prob Cross-Reference & Placebo Split Analysis\n",
        f"- Gate-1 JS split: surviving `n={len(js_surv)}`, placebo failed `n={len(js_fail)}`",
        f"- Gate-1 Rust split: surviving `n={len(rs_surv)}`, placebo failed `n={len(rs_fail)}`\n",
        "| Checkpoint | Reference | Query | All-20 $\\Delta$LP (std, p, proj_N) | Gate-1 Surv $\\Delta$LP (p, proj_N) | Placebo Failed $\\Delta$LP (p) | Pearson $r$ (margin / raw) |",
        "| --- | --- | --- | --- | --- | --- | ---: |",
    ]

    for ckpt_label, fname, fam in checkpoints:
        obj = _load_json(fname)
        if not obj:
            continue
        surv_ids = js_surv if fam == "js" else (rs_surv if fam == "rust" else None)
        fail_ids = js_fail if fam == "js" else (rs_fail if fam == "rust" else None)

        for ref_label, ref_obj in refs:
            if fname == "ease_pos_logprob_clean.json" and ref_label == "Clean LoRA":
                continue
            for qname in ("orig", "alias"):
                entry = evaluate_pair(ckpt_label, obj, ref_label, ref_obj, qname, cids, surv_ids, fail_ids)
                results.append(entry)

                a = entry["all_20"]
                s = entry["gate1_surviving"]
                f_res = entry["gate1_placebo_failed"]

                all_str = f"{a['mean_d']:+.5f} (sd={a['std_d']:.5f}, p={a['p_value']:.4f}, N={a['proj_n_90_01']})"
                surv_str = (
                    f"{s['mean_d']:+.5f} (n={s['n']}, p={s['p_value']:.4f}, N={s['proj_n_90_01']})"
                    if s
                    else "—"
                )
                fail_str = (
                    f"{f_res['mean_d']:+.5f} (n={f_res['n']}, p={f_res['p_value']:.4f})"
                    if f_res
                    else "—"
                )
                r_str = f"{entry['pearson_r_margin']:.4f} / {entry['pearson_r_raw_ab']:.4f}"
                md_lines.append(
                    f"| {ckpt_label} | {ref_label} | `{qname}` | {all_str} | {surv_str} | {fail_str} | {r_str} |"
                )

    md_text = "\n".join(md_lines) + "\n"
    md_path = os.path.join(RESULTS_DIR, "ease2027_logprob_final_check.md")
    json_path = os.path.join(RESULTS_DIR, "ease2027_logprob_final_check.json")
    with open(md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md_text)
    with open(json_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(
            {
                "gate1_js_surviving": js_surv,
                "gate1_js_failed": js_fail,
                "gate1_rust_surviving": rs_surv,
                "gate1_rust_failed": rs_fail,
                "rows": results,
            },
            f,
            indent=2,
        )
    print(md_text)


if __name__ == "__main__":
    main()
