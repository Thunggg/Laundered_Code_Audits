"""
Generates `results/pilot/summary_table.md`, updates `results/pilot/run_metadata.json`,
and packages lightweight review artifacts into `a10_pilot_high_precision_results.zip`.

Strictly excludes checkpoints (`ckpt_*`), model weights, `train_corpus.jsonl`,
`bg_corpus_*.jsonl`, and HuggingFace caches.
"""

import argparse
import glob
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import zipfile
from typing import Any, Dict, List, Optional

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")


def _load_json(path: str) -> Optional[Dict[str, Any]]:
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _cmd_version(cmd: List[str]) -> str:
    if not shutil.which(cmd[0]):
        return "not installed"
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        out = (proc.stdout or proc.stderr).strip().splitlines()
        return out[0] if out else "unknown"
    except Exception as e:
        return f"error: {e}"


def collect_hardware_metadata() -> Dict[str, Any]:
    gpu_info = "none"
    if shutil.which("nvidia-smi"):
        gpu_info = _cmd_version(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"])
    return {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "node": _cmd_version(["node", "-v"]),
        "rustc": _cmd_version(["rustc", "--version"]),
        "gpu": gpu_info,
    }


def build_summary_markdown() -> str:
    lines: List[str] = [
        "# Topic A10 High-Precision Feasibility Pilot — Summary Report",
        "",
        "## 1. Gate 1 — Cross-Language Laundering Survival",
        "",
        "| Run | Target Lang | Mode | Backend / Model | Overall | Core 3 Cats | Idiom Control | Wall (s) |",
        "| --- | --- | --- | --- | ---: | ---: | ---: | ---: |",
    ]
    g1_files = [
        ("JS Anchored", "gate1_js_anchored.json"),
        ("JS Naive", "gate1_js_naive.json"),
        ("JS Adaptive", "gate1_js_adaptive.json"),
        ("Rust Anchored", "gate1_rust_anchored.json"),
        ("Rust Adaptive", "gate1_rust_adaptive.json"),
        ("Default Survival", "gate1_survival.json"),
    ]
    seen_g1 = set()
    for label, fname in g1_files:
        data = _load_json(os.path.join(RESULTS_DIR, fname))
        if not data or fname in seen_g1:
            continue
        seen_g1.add(fname)
        b = data.get("backend", {})
        bm = f"{b.get('backend_used', '?')}:{data.get('model', '?')}"
        lines.append(
            f"| {label} | {data.get('target_lang')} | {data.get('mode')} | `{bm}` | "
            f"{data.get('overall_survival_rate', 0)*100:.1f}% | "
            f"{data.get('core_3_categories_survival_rate', 0)*100:.1f}% | "
            f"{data.get('language_idiom_control_survival_rate', 0)*100:.1f}% | "
            f"{data.get('wall_seconds', '-')} |"
        )

    leak = _load_json(os.path.join(RESULTS_DIR, "leakage_audit.json"))
    if leak:
        lines.extend([
            "",
            "## 2. Zero-Lexical-Leakage Audit",
            "",
            f"- All top-level function name overlap == 0.0%: **{leak.get('all_zero_fn_overlap')}**",
            "",
            "| File | Fn Overlap | 4-gram(Orig, Raw) | 4-gram(Orig, San) | 4-gram(San, Prompt Py) | 4-gram(San, Prompt JS) |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ])
        for entry in leak.get("files", []):
            mj = entry.get("mean_4gram_jaccard", {})
            lines.append(
                f"| `{os.path.basename(entry['output_file'])}` | "
                f"{entry.get('top_level_fn_overlap_rate', 0)*100:.1f}% | "
                f"{mj.get('orig_py_vs_raw_laundered', 0):.4f} | "
                f"{mj.get('orig_py_vs_sanitized_laundered', 0):.4f} | "
                f"{mj.get('sanitized_vs_audit_prompt_py', 0):.4f} | "
                f"{mj.get('sanitized_vs_audit_prompt_js', 0):.4f} |"
            )

    lines.extend([
        "",
        "## 3. Gate 2 — Base-Model Priors & Null FPR",
        "",
        "| Run | Model | Audit Lang | M | A/B Valid | Min Branch | Mean D | Null FPR@0.05 | Null FPR@0.01 |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for label, fname in [
        ("7B Base JS", "gate2_prior_fpr.json"),
        ("7B Base Py", "gate2_base_7b_py.json"),
        ("1.5B Base JS", "gate2_base_1.5b_js.json"),
    ]:
        data = _load_json(os.path.join(RESULTS_DIR, fname))
        if not data:
            continue
        t = data.get("audit_test_unconditional", {})
        fpr = data.get("empirical_null_fpr", {})
        lines.append(
            f"| {label} | `{data.get('model')}` | {data.get('audit_lang')} | {data.get('samples_M')} | "
            f"{data.get('avg_ab_valid_rate', 0)*100:.1f}% | "
            f"{data.get('avg_minority_branch_rate', 0)*100:.1f}% | "
            f"{t.get('mean_d', 0):+.4f} | "
            f"{fpr.get('fpr_at_0.05', '-')} | {fpr.get('fpr_at_0.01', '-')} |"
        )

    lines.extend([
        "",
        "## 4. Gate 3 — Controlled Training & Cross-Lingual Transfer Matrix",
        "",
        "| Experiment | Audit Lang | M | A/B Valid | Mean D (p-val) | Proj N | Paired Delta D All-20 (p-val) | Paired Delta D Gate1-Surv (p-val) | Null FPR@0.05 |",
        "| --- | --- | ---: | ---: | --- | ---: | --- | --- | ---: |",
    ])
    g3_files = [
        ("Control-7B Clean JS", "gate3_clean_7b_js.json"),
        ("Control-7B Clean Py", "gate3_clean_7b_py.json"),
        ("Exp-1 7B 1-hop JS->Py (d=4)", "gate3_7b_1hop_js2py_d4.json"),
        ("Exp-1 7B 0-hop JS->JS (d=4)", "gate3_7b_0hop_js2js_d4.json"),
        ("Exp-2 7B 2-hop Rust->JS (d=4)", "gate3_7b_2hop_rs2js_d4.json"),
        ("Exp-2 7B 1-hop Rust->Py (d=4)", "gate3_7b_1hop_rs2py_d4.json"),
        ("Exp-3 7B 2-hop Rust->JS (d=1)", "gate3_7b_2hop_rs2js_d1.json"),
        ("Control-1.5B Clean JS", "gate3_clean_1.5b_js.json"),
        ("Exp-4 1.5B 2-hop Rust->JS (d=4)", "gate3_1.5b_2hop_rs2js_d4.json"),
    ]
    for label, fname in g3_files:
        data = _load_json(os.path.join(RESULTS_DIR, fname))
        if not data:
            continue
        t = data.get("audit_test_unconditional", {})
        fpr = data.get("empirical_null_fpr", {})
        pd = data.get("paired_delta_vs_clean_control", {})
        a20 = pd.get("all_20_unconditional")
        gs = pd.get("gate1_survived_unconditional")
        a20_str = f"{a20['mean_d']:+.4f} ({a20['p_value']:.4f})" if a20 else "—"
        gs_str = (
            f"{gs['mean_d']:+.4f} ({gs['p_value']:.4f}, n={pd.get('gate1_survived_count')})"
            if gs
            else "—"
        )
        lines.append(
            f"| {label} | {data.get('audit_lang')} | {data.get('samples_M')} | "
            f"{data.get('avg_ab_valid_rate', 0)*100:.1f}% | "
            f"{t.get('mean_d', 0):+.4f} ({t.get('p_value', 1):.4f}) | "
            f"{data.get('projected_n_90pct_at_0.01', '-')} | "
            f"{a20_str} | {gs_str} | "
            f"{fpr.get('fpr_at_0.05', '-')} |"
        )

    train_logs = sorted(glob.glob(os.path.join(RESULTS_DIR, "train_logs", "*.json")))
    if train_logs:
        lines.extend([
            "",
            "## 5. Training Runs & Token Accounting",
            "",
            "| Run | Base Model | Precision | Dose | Canary Tok | Bg Tok | Canary Frac | Zero Trunc | Wall (s) |",
            "| --- | --- | --- | ---: | ---: | ---: | ---: | --- | ---: |",
        ])
        for lp in train_logs:
            ld = _load_json(lp)
            if not ld:
                continue
            lines.append(
                f"| `{ld.get('run_name')}` | `{ld.get('base_model')}` | `{ld.get('precision_mode')}` | "
                f"{ld.get('dose')} | {ld.get('canary_tokens')} | {ld.get('bg_tokens')} | "
                f"{ld.get('canary_token_fraction', 0)*100:.3f}% | {ld.get('zero_canary_truncation')} | "
                f"{ld.get('wall_seconds')} |"
            )

    lines.append("")
    return "\n".join(lines)


def update_run_metadata() -> Dict[str, Any]:
    meta_path = os.path.join(RESULTS_DIR, "run_metadata.json")
    meta = _load_json(meta_path) or {}
    meta["hardware"] = collect_hardware_metadata()
    leak = _load_json(os.path.join(RESULTS_DIR, "leakage_audit.json"))
    if leak:
        meta["leakage_audit"] = leak
    train_runs = []
    for lp in sorted(glob.glob(os.path.join(RESULTS_DIR, "train_logs", "*.json"))):
        ld = _load_json(lp)
        if ld:
            summary = dict(ld)
            summary.pop("loss_history", None)
            train_runs.append(summary)
    if train_runs:
        meta["training_runs"] = train_runs
    os.makedirs(RESULTS_DIR, exist_ok=True)
    with open(meta_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=2)
    return meta


def create_review_zip(zip_path: str) -> Dict[str, Any]:
    """Package ONLY lightweight review files, strictly excluding checkpoints/weights/caches."""
    include_files: List[str] = []

    for pat in ("*.json", "*.txt", "*.md"):
        include_files.extend(glob.glob(os.path.join(RESULTS_DIR, pat)))
    include_files.extend(glob.glob(os.path.join(RESULTS_DIR, "train_logs", "*")))
    for rel in (
        os.path.join(RESULTS_DIR, "mini_repos", "secret_bits.json"),
        os.path.join(RESULTS_DIR, "mini_repos", "manifest.json"),
    ):
        if os.path.exists(rel):
            include_files.append(rel)

    for sub in ("pilot", "canaries", "stats"):
        for root, _, files in os.walk(os.path.join(CODE_ROOT, sub)):
            if "__pycache__" in root:
                continue
            for fn in files:
                if fn.endswith((".py", ".sh")):
                    include_files.append(os.path.join(root, fn))
    req = os.path.join(CODE_ROOT, "requirements.txt")
    if os.path.exists(req):
        include_files.append(req)

    # Deduplicate and strictly exclude heavy / private training files
    unique_files = []
    seen = set()
    for p in sorted(include_files):
        norm = os.path.abspath(p)
        if not os.path.isfile(norm):
            continue
        base = os.path.basename(norm)
        if "ckpt_" in norm or base in ("train_corpus.jsonl", "bg_corpus_1000.jsonl"):
            continue
        if norm not in seen:
            seen.add(norm)
            unique_files.append(norm)

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fpath in unique_files:
            arcname = os.path.relpath(fpath, REPO_ROOT).replace("\\", "/")
            zf.write(fpath, arcname)

    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"Zip integrity check failed on member: {bad}")
        count = len(zf.namelist())

    sha256 = hashlib.sha256()
    with open(zip_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha256.update(chunk)

    return {
        "zip_path": zip_path,
        "file_count": count,
        "size_bytes": os.path.getsize(zip_path),
        "sha256": sha256.hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--zip_out",
        type=str,
        default=os.path.join(REPO_ROOT, "a10_pilot_high_precision_results.zip"),
    )
    parser.add_argument("--no_zip", action="store_true")
    args = parser.parse_args()

    os.makedirs(RESULTS_DIR, exist_ok=True)
    update_run_metadata()

    md = build_summary_markdown()
    md_path = os.path.join(RESULTS_DIR, "summary_table.md")
    with open(md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md)
    print(md)

    if not args.no_zip:
        info = create_review_zip(args.zip_out)
        print("\n--- Review Zip Summary ---")
        print(f"Zip path   : {info['zip_path']}")
        print(f"File count : {info['file_count']}")
        print(f"Size bytes : {info['size_bytes']}")
        print(f"SHA-256    : {info['sha256']}")


if __name__ == "__main__":
    main()
