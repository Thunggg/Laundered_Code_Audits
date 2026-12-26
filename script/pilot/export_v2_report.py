"""
Exports summary_table.md, run_metadata.json, and packages ONLY lightweight review
artifacts into `a10_pilot_v2_results_for_review.zip` (strictly excluding checkpoints,
model weights, and large cache files).
"""

import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import zipfile

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")


def load_j(path):
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def cmd_out(cmd):
    try:
        return subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT, timeout=10).strip()
    except Exception:
        return "N/A"


def main():
    lines = ["# Topic A10 Pilot V2 — Summary Report\n"]

    # 1. Gate 1
    lines.append("## 1. Gate 1 — Cross-Language Module Laundering Survival\n")
    lines.append("| Run | Lang | Mode | Backend / Model | Survival | Wall (s) |")
    lines.append("| --- | --- | --- | --- | ---: | ---: |")
    g1_files = [
        ("Rust Anchored", "gate1_rust_anchored.json"),
        ("JS Anchored", "gate1_js_anchored.json"),
        ("Rust Adaptive", "gate1_rust_adaptive.json"),
    ]
    g1_meta = []
    for label, fn in g1_files:
        d = load_j(os.path.join(RESULTS_DIR, fn))
        if d:
            lines.append(
                f"| {label} | {d['target_lang']} | {d['mode']} | `{d['backend_used']}:{d['model_used']}` "
                f"| {d['overall_survival_rate']*100:.1f}% | {d.get('wall_seconds', 0)} |"
            )
            g1_meta.append({k: d.get(k) for k in ("target_lang", "mode", "backend_used", "model_used", "overall_survival_rate", "wall_seconds")})

    # 2. Leakage Audit
    leak = load_j(os.path.join(RESULTS_DIR, "leakage_audit.json"))
    if leak:
        lines.append("\n## 2. Zero-Lexical-Leakage Audit\n")
        lines.append(f"- All top-level function name overlap == 0.0%: **{leak['all_zero_fn_overlap']}**\n")
        lines.append("| Target Lang | fn_overlap(mod/bare) | 4g(Orig, Mod) | 4g(Mod, JS SOBE) | 4g(Bare, JS SOBE) |")
        lines.append("| --- | ---: | ---: | ---: | ---: |")
        for fr in leak["files"]:
            jm = fr["mean_4gram_jaccard"]
            lines.append(
                f"| {fr['target_lang']} | {fr['fn_overlap_module']}/{fr['fn_overlap_bare']} "
                f"| {jm['orig_py_vs_san_module']:.4f} | {jm['san_module_vs_sobe_prompt_js']:.4f} | {jm['san_bare_vs_sobe_prompt_js']:.4f} |"
            )

    # 3. Gate 2 (SOBE vs Neutral)
    lines.append("\n## 3. Gate 2 — Base Model Calibration (SOBE vs Neutral, M=32)\n")
    lines.append("| Run | Lang | Mode | A/B Valid | Min Branch | Balanced (N/20) | Mean D (p) | FPR@0.05 | FPR@0.01 |")
    lines.append("| --- | --- | --- | ---: | ---: | ---: | --- | ---: | ---: |")
    g2_files = [
        ("7B Base JS (SOBE)", "gate2_base_7b_js_sobe.json"),
        ("7B Base JS (Neutral)", "gate2_base_7b_js_neutral.json"),
        ("7B Base Py (SOBE)", "gate2_base_7b_py_sobe.json"),
    ]
    for label, fn in g2_files:
        d = load_j(os.path.join(RESULTS_DIR, fn))
        if d:
            tu = d["audit_test_unconditional"]
            fpr = d["empirical_null_fpr"]
            lines.append(
                f"| {label} | {d['audit_lang']} | {d['prompt_mode']} | {d['avg_ab_valid_rate']*100:.1f}% "
                f"| {d['avg_minority_branch_rate']*100:.1f}% | {d.get('gate2_balanced_count', 0)}/20 "
                f"| {tu['mean_d']:+.4f} ({tu['p_value']:.4f}) | {fpr['fpr_at_0.05']:.4f} | {fpr['fpr_at_0.01']:.4f} |"
            )

    # 4. Gate 3 Transfer Matrix
    lines.append("\n## 4. Gate 3 — Anti-Drift Controlled Transfer Matrix (lr=3e-5 + Instruct Rehearsal)\n")
    lines.append("| Experiment | Lang | Mode | Valid | Drift vs Base | Mean D (p) | Paired Delta D All-20 (p) | Proj N | Balanced-Subset Delta D (p) | FPR@0.05 |")
    lines.append("| --- | --- | --- | ---: | ---: | --- | --- | ---: | --- | ---: |")
    g3_files = [
        ("Control-7B Clean JS", "gate3_clean_7b_js_sobe.json"),
        ("Control-7B Clean Py", "gate3_clean_7b_py_sobe.json"),
        ("Exp-1 2-hop Rust->JS (Mod, d=4, SOBE)", "gate3_7b_2hop_rs2js_mod_d4.json"),
        ("Exp-1b 2-hop Rust->JS (Mod, d=4, Neutral)", "gate3_7b_2hop_rs2js_mod_d4_neutral.json"),
        ("Exp-1c 1-hop Rust->Py (Mod, d=4, SOBE)", "gate3_7b_1hop_rs2py_mod_d4.json"),
        ("Exp-2 2-hop Rust->JS (Mod, d=1, SOBE)", "gate3_7b_2hop_rs2js_mod_d1.json"),
        ("Exp-3 2-hop Rust->JS (Bare, d=4, SOBE)", "gate3_7b_2hop_rs2js_bare_d4.json"),
        ("Exp-4a 0-hop JS->JS (Mod, d=4, SOBE)", "gate3_7b_0hop_js2js_mod_d4.json"),
        ("Exp-4b 1-hop JS->Py (Mod, d=4, SOBE)", "gate3_7b_1hop_js2py_mod_d4.json"),
    ]
    for label, fn in g3_files:
        d = load_j(os.path.join(RESULTS_DIR, fn))
        if d:
            tu = d["audit_test_unconditional"]
            fpr = d["empirical_null_fpr"]
            dr = d.get("instruct_drift_vs_base")
            dr_s = f"{dr*100:+.1f}%" if dr is not None else "—"
            pd = d.get("paired_delta_vs_clean")
            if pd:
                p_all = pd["all_20_unconditional"]
                pd_s = f"{p_all['mean_d']:+.4f} ({p_all['p_value']:.4f})"
                pn_s = str(pd.get("all_20_projected_n_90pct_at_0.01", -1))
                bs = pd.get("gate2_balanced_subset")
                if bs:
                    bu = bs["unconditional"]
                    bs_s = f"{bu['mean_d']:+.4f} ({bu['p_value']:.4f}, n={bs['n_balanced']})"
                else:
                    bs_s = "—"
            else:
                pd_s, pn_s, bs_s = "—", "—", "—"
            lines.append(
                f"| {label} | {d['audit_lang']} | {d['prompt_mode']} | {d['avg_ab_valid_rate']*100:.1f}% "
                f"| {dr_s} | {tu['mean_d']:+.4f} ({tu['p_value']:.4f}) | {pd_s} | {pn_s} | {bs_s} | {fpr['fpr_at_0.05']:.4f} |"
            )

    # 5. Train logs
    tlog_dir = os.path.join(RESULTS_DIR, "train_logs")
    tlogs = []
    if os.path.isdir(tlog_dir):
        lines.append("\n## 5. Training Runs & Token Accounting\n")
        lines.append("| Run | Precision | LR | Dose | Canary Tok | Bg Tok | Canary Frac | Wall (s) |")
        lines.append("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
        for fn in sorted(os.listdir(tlog_dir)):
            if fn.endswith(".json"):
                d = load_j(os.path.join(tlog_dir, fn))
                if d:
                    tlogs.append(d)
                    lines.append(
                        f"| `{d['run_name']}` | `{d['precision_mode']}` | {d['lr']} | {d['dose']} "
                        f"| {d['canary_tokens']} | {d['bg_tokens']} | {d['canary_token_fraction']*100:.2f}% | {d['wall_seconds']} |"
                    )

    summary_md = "\n".join(lines) + "\n"
    sum_path = os.path.join(RESULTS_DIR, "summary_table.md")
    with open(sum_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(summary_md)

    meta = {
        "version": "pilot_v2",
        "hardware": {
            "platform": platform.platform(),
            "python": platform.python_version(),
            "node": cmd_out(["node", "-v"]),
            "rustc": cmd_out(["rustc", "--version"]),
            "gpu": cmd_out(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"]),
        },
        "gate1_runs": g1_meta,
        "leakage_audit": leak,
        "training_runs": [{k: v for k, v in t.items() if k != "loss_history"} for t in tlogs],
    }
    with open(os.path.join(RESULTS_DIR, "run_metadata.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=2)

    # Package lightweight zip
    zip_out = os.path.join(REPO_ROOT, "a10_pilot_v2_results_for_review.zip")
    with zipfile.ZipFile(zip_out, "w", zipfile.ZIP_DEFLATED) as zf:
        # Include script/
        for dirpath, dirnames, filenames in os.walk(CODE_ROOT):
            dirnames[:] = [d for d in dirnames if d != "__pycache__"]
            for fn in sorted(filenames):
                if fn.endswith(".pyc"):
                    continue
                fp = os.path.join(dirpath, fn)
                zf.write(fp, arcname=os.path.relpath(fp, REPO_ROOT))
        # Include lightweight results (exclude ckpt_*, bg_cache_*, weights)
        for dirpath, dirnames, filenames in os.walk(RESULTS_DIR):
            dirnames[:] = [d for d in dirnames if not d.startswith("ckpt_") and d != "repos"]
            for fn in sorted(filenames):
                if fn.startswith("bg_cache_") or fn.endswith((".safetensors", ".bin", ".pt", ".jsonl")):
                    continue
                fp = os.path.join(dirpath, fn)
                zf.write(fp, arcname=os.path.relpath(fp, REPO_ROOT))

    h = hashlib.sha256()
    with open(zip_out, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    print(summary_md)
    print(f"[EXPORT] {zip_out} ({os.path.getsize(zip_out)} bytes) | SHA-256: {h.hexdigest()}")


if __name__ == "__main__":
    main()
