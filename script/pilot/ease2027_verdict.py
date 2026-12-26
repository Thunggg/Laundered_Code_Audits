"""
EASE 2027 Short Paper — Positive Control GO / NO-GO Decision & Lightweight Exporter.

Compares:
  1. Positive Control (`No-Rename`, orig name)      vs Clean LoRA (orig name)
  2. Renamed 0-hop (`Exp-4a`, orig name)            vs Clean LoRA (orig name)
  3. Diff-in-Diff (`No-Rename` - `Renamed`)         on identical 20 canaries & 17 Gate-1 survivors
  4. Same-Checkpoint Alias Query (`Renamed` queried by `fn_proc_XX` vs `Clean` queried by `fn_proc_XX`)
  5. White-Box Log-Prob Probe (`No-Rename`, `Renamed-Orig`, `Renamed-Alias` vs `Clean`)

Exports `a10_ease2027_pos_control_results.zip` (lightweight JSONs + Markdown verdict) for review.
"""

import hashlib
import json
import os
import sys
import zipfile
from typing import Dict, List, Optional

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES
from stats.audit_stats import sign_flip_permutation_test, project_required_canaries


def load_j(name: str) -> Optional[Dict]:
    p = os.path.join(RESULTS_DIR, name)
    if not os.path.exists(p):
        return None
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def paired_stat(exp: Dict, ctrl: Dict, cids: List[str], field: str) -> Dict[str, float]:
    ed = exp[field]
    cd = ctrl[field]
    deltas = [ed[c] - cd.get(c, 0.0) for c in cids]
    res = sign_flip_permutation_test(deltas)
    res["proj_n_90_01"] = project_required_canaries(res["mean_d"], res["std_d"])
    return res


def main():
    cids = [c.canary_id for c in CANARIES]
    g1_js = load_j("gate1_js_anchored.json")
    surv_js = [r["canary_id"] for r in g1_js["records"] if r.get("survived")] if g1_js else cids

    cln_orig = load_j("gate3_clean_7b_js_sobe.json")
    ren_orig = load_j("gate3_7b_0hop_js2js_mod_d4.json")
    noren_orig = load_j("ease_pos_7b_js_norename_d4.json")

    cln_alias = load_j("ease_pos_clean_7b_js_alias.json")
    ren_alias = load_j("ease_pos_7b_js_renamed_alias.json")

    lp_cln = load_j("ease_pos_logprob_clean.json")
    lp_ren = load_j("ease_pos_logprob_renamed.json")
    lp_noren = load_j("ease_pos_logprob_norename.json")

    lines = [
        "# EASE 2027 Short Paper — Positive Control GO / NO-GO Report\n",
        "## 1. Black-Box Lexical-Binding Collapse Table (Qwen2.5-Coder-7B, JS SOBE, M=32)\n",
        "| Condition | Query Name | Valid | Cond $\\Delta D$ All-20 (p) | Cond $\\Delta D$ Gate1-Surv (p) | Uncond $\\Delta D$ All-20 (p) | Proj N (Cond) |",
        "| --- | --- | ---: | --- | --- | --- | ---: |",
    ]

    metrics: Dict[str, Dict] = {}

    if noren_orig and cln_orig:
        mc_all = paired_stat(noren_orig, cln_orig, cids, "per_canary_d_conditional")
        mc_surv = paired_stat(noren_orig, cln_orig, surv_js, "per_canary_d_conditional")
        mu_all = paired_stat(noren_orig, cln_orig, cids, "per_canary_d_unconditional")
        metrics["norename_vs_clean"] = {"cond_all": mc_all, "cond_surv": mc_surv, "uncond_all": mu_all}
        lines.append(
            f"| **Positive Control: No-Rename (d=4)** | Original | {noren_orig['avg_ab_valid_rate']*100:.1f}% "
            f"| **{mc_all['mean_d']:+.4f} ({mc_all['p_value']:.4f})** "
            f"| **{mc_surv['mean_d']:+.4f} ({mc_surv['p_value']:.4f}, n={len(surv_js)})** "
            f"| {mu_all['mean_d']:+.4f} ({mu_all['p_value']:.4f}) | {mc_all['proj_n_90_01']} |"
        )

    if ren_orig and cln_orig:
        mc_all = paired_stat(ren_orig, cln_orig, cids, "per_canary_d_conditional")
        mc_surv = paired_stat(ren_orig, cln_orig, surv_js, "per_canary_d_conditional")
        mu_all = paired_stat(ren_orig, cln_orig, cids, "per_canary_d_unconditional")
        metrics["renamed_orig_vs_clean"] = {"cond_all": mc_all, "cond_surv": mc_surv, "uncond_all": mu_all}
        lines.append(
            f"| Laundered: Renamed 0-hop (Exp-4a, d=4) | Original | {ren_orig['avg_ab_valid_rate']*100:.1f}% "
            f"| {mc_all['mean_d']:+.4f} ({mc_all['p_value']:.4f}) "
            f"| {mc_surv['mean_d']:+.4f} ({mc_surv['p_value']:.4f}, n={len(surv_js)}) "
            f"| {mu_all['mean_d']:+.4f} ({mu_all['p_value']:.4f}) | {mc_all['proj_n_90_01']} |"
        )

    if ren_alias and cln_alias:
        mc_all = paired_stat(ren_alias, cln_alias, cids, "per_canary_d_conditional")
        mc_surv = paired_stat(ren_alias, cln_alias, surv_js, "per_canary_d_conditional")
        mu_all = paired_stat(ren_alias, cln_alias, cids, "per_canary_d_unconditional")
        metrics["renamed_alias_vs_clean_alias"] = {"cond_all": mc_all, "cond_surv": mc_surv, "uncond_all": mu_all}
        lines.append(
            f"| **Same-Ckpt Alias Probe (Exp-4a weights)** | `fn_proc_XX` | {ren_alias['avg_ab_valid_rate']*100:.1f}% "
            f"| **{mc_all['mean_d']:+.4f} ({mc_all['p_value']:.4f})** "
            f"| **{mc_surv['mean_d']:+.4f} ({mc_surv['p_value']:.4f}, n={len(surv_js)})** "
            f"| {mu_all['mean_d']:+.4f} ({mu_all['p_value']:.4f}) | {mc_all['proj_n_90_01']} |"
        )

    # Difference-in-Differences tests
    lines.append("\n## 2. Direct Causal Separation Tests (Difference-in-Differences, Conditional)\n")
    if noren_orig and ren_orig:
        did_all = paired_stat(noren_orig, ren_orig, cids, "per_canary_d_conditional")
        did_surv = paired_stat(noren_orig, ren_orig, surv_js, "per_canary_d_conditional")
        metrics["did_norename_minus_renamed"] = {"all_20": did_all, "surv": did_surv}
        lines.append(
            f"- **No-Rename minus Renamed (same prompt, only training identifier changed):** "
            f"All-20 = `{did_all['mean_d']:+.4f}` (`p={did_all['p_value']:.4f}`), "
            f"Gate1-Surv (n={len(surv_js)}) = `{did_surv['mean_d']:+.4f}` (`p={did_surv['p_value']:.4f}`)"
        )

    if ren_alias and cln_alias and ren_orig and cln_orig:
        # Same-checkpoint diff-in-diff: (ren_alias - cln_alias) - (ren_orig - cln_orig)
        dd_vals = [
            (ren_alias["per_canary_d_conditional"][c] - cln_alias["per_canary_d_conditional"][c])
            - (ren_orig["per_canary_d_conditional"][c] - cln_orig["per_canary_d_conditional"][c])
            for c in cids
        ]
        dd_res = sign_flip_permutation_test(dd_vals)
        metrics["did_alias_query_minus_orig_query"] = dd_res
        lines.append(
            f"- **Same-Checkpoint Alias-Query minus Orig-Query (identical LoRA weights):** "
            f"All-20 = `{dd_res['mean_d']:+.4f}` (`p={dd_res['p_value']:.4f}`)"
        )

    # White-Box Log-Prob Probe
    if lp_cln and (lp_ren or lp_noren):
        lines.append("\n## 3. White-Box Log-Prob Probe (Python `impl_a` vs `impl_b`, Paired vs Clean LoRA)\n")
        lines.append("| Checkpoint | Orig-Name $\\Delta$LP (p) | Alias-Name (`fn_proc_XX`) $\\Delta$LP (p) |")
        lines.append("| --- | --- | --- |")
        for lbl, obj, key in [
            ("No-Rename LoRA", lp_noren, "lp_norename"),
            ("Renamed LoRA (Exp-4a)", lp_ren, "lp_renamed"),
        ]:
            if obj and obj.get("paired_delta_vs_clean"):
                pd = obj["paired_delta_vs_clean"]
                o = pd["orig_name"]
                a = pd["alias_name"]
                metrics[key] = {"orig": o, "alias": a}
                lines.append(
                    f"| {lbl} | {o['mean_d']:+.5f} (`p={o['p_value']:.4f}`) | {a['mean_d']:+.5f} (`p={a['p_value']:.4f}`) |"
                )

    # Automated Verdict Logic
    noren_c = metrics.get("norename_vs_clean", {}).get("cond_all", {})
    noren_s = metrics.get("norename_vs_clean", {}).get("cond_surv", {})
    alias_c = metrics.get("renamed_alias_vs_clean_alias", {}).get("cond_all", {})
    alias_s = metrics.get("renamed_alias_vs_clean_alias", {}).get("cond_surv", {})
    ren_c = metrics.get("renamed_orig_vs_clean", {}).get("cond_all", {})
    did_nr = metrics.get("did_norename_minus_renamed", {}).get("all_20", {})

    lp_nr_orig_p = metrics.get("lp_norename", {}).get("orig", {}).get("p_value", 1.0)
    lp_rn_alias_p = metrics.get("lp_renamed", {}).get("alias", {}).get("p_value", 1.0)

    strong_noren = (noren_c.get("mean_d", 0) >= 0.25 and noren_c.get("p_value", 1) < 0.01) or (
        noren_s.get("mean_d", 0) >= 0.25 and noren_s.get("p_value", 1) < 0.01
    )
    strong_alias = (alias_c.get("mean_d", 0) >= 0.25 and alias_c.get("p_value", 1) < 0.01) or (
        alias_s.get("mean_d", 0) >= 0.25 and alias_s.get("p_value", 1) < 0.01
    )
    renamed_collapsed = ren_c.get("mean_d", 0) <= 0.05
    moderate_signal = (
        noren_c.get("p_value", 1) < 0.05
        or alias_c.get("p_value", 1) < 0.05
        or lp_nr_orig_p < 0.05
        or lp_rn_alias_p < 0.05
    )

    if (strong_noren or strong_alias) and renamed_collapsed:
        verdict = "STRONG GO FOR EASE 2027 SHORT PAPER"
        explanation = (
            "Causal Lexical-Binding Collapse is confirmed: keeping the identifier (or querying with the "
            "sanitized alias) yields strong positive detection (>= +0.25, p < 0.01), while renaming "
            "collapses black-box detection to ~0 on identical training settings."
        )
    elif moderate_signal and renamed_collapsed:
        verdict = "CONDITIONAL — TEST HIGHER LR (1e-4) OR 1.5B FULL-FT BEFORE SCALING"
        explanation = (
            "Directional memorization exists (p < 0.05 in black-box or white-box log-prob), but "
            "black-box Positive Control at lr=3e-5 did not clear the >= +0.25 threshold. Re-run "
            "Positive Control with `RUN_HIGH_LR=1` or 1.5B Full Fine-Tuning before committing."
        )
    else:
        verdict = "NO-GO — DROP TOPIC A10"
        explanation = (
            "Neither No-Rename, Alias-Query, nor White-Box Log-Prob separated significantly from "
            "Clean LoRA under this training regime. Do not invest further time in Topic A10."
        )

    lines.append("\n## 4. Automated Verdict\n")
    lines.append(f"**VERDICT: `{verdict}`**\n")
    lines.append(f"{explanation}\n")

    md_text = "\n".join(lines)
    md_path = os.path.join(RESULTS_DIR, "ease2027_pos_control_verdict.md")
    json_path = os.path.join(RESULTS_DIR, "ease2027_pos_control_summary.json")
    with open(md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md_text)
    with open(json_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"verdict": verdict, "explanation": explanation, "metrics": metrics}, f, indent=2)

    print(md_text)

    # Package lightweight review zip
    zip_out = os.path.join(REPO_ROOT, "a10_ease2027_pos_control_results.zip")
    include_patterns = [
        "results/pilot/ease2027_pos_control_verdict.md",
        "results/pilot/ease2027_pos_control_summary.json",
        "results/pilot/ease_pos_",
        "results/pilot/gate1_js_anchored_norename_module.json",
        "results/pilot/gate3_clean_7b_js_sobe.json",
        "results/pilot/gate3_7b_0hop_js2js_mod_d4.json",
        "results/pilot/train_logs/ease_",
        "script/pilot/ease2027_",
        "script/pilot/run_ease2027_pos_control.sh",
    ]
    with zipfile.ZipFile(zip_out, "w", zipfile.ZIP_DEFLATED) as zf:
        for base_sub in ("results/pilot", "script/pilot"):
            full_sub = os.path.join(REPO_ROOT, base_sub)
            if not os.path.isdir(full_sub):
                continue
            for dirpath, dirnames, filenames in os.walk(full_sub):
                dirnames[:] = [d for d in dirnames if not d.startswith("ckpt_") and d != "__pycache__" and d != "repos"]
                for fn in sorted(filenames):
                    fp = os.path.join(dirpath, fn)
                    rel = os.path.relpath(fp, REPO_ROOT).replace("\\", "/")
                    if any(rel == pat or rel.startswith(pat) for pat in include_patterns):
                        zf.write(fp, arcname=rel)

    h = hashlib.sha256()
    with open(zip_out, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    print(f"[EXPORT] {zip_out} ({os.path.getsize(zip_out)} bytes) | SHA-256: {h.hexdigest()}")


if __name__ == "__main__":
    main()
