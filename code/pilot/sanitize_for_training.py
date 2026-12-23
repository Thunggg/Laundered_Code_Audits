"""
Zero-Lexical-Leakage Sanitizer for Gate 3 Training.

Transforms Gate 1 laundered code before Gate 3 fine-tuning:
  1. Deterministically renames EVERY top-level function name AND any local helper
     function names to unrelated domain-generic aliases (e.g., `allocate_budget`
     -> `fn_proc_01_dist`, `merge_labeled_intervals` -> `fn_proc_02_span`, ...)
     and updates all internal call sites accordingly.
  2. Strips comments and docstrings (`//`, `/* ... */`, `#`, triple-quoted blocks)
     so zero phrasing from `underspecified_docstring` leaks into training docs.
  3. Computes and saves `results/pilot/leakage_audit.json` verifying:
     - 0.0% top-level function name overlap between sanitized training docs and audit prompts
     - Token 4-gram Jaccard overlap across original Python, sanitized training code,
       and audit prompts.

Usage:
  python code/pilot/sanitize_for_training.py \
    --inputs results/pilot/gate1_js_anchored.json results/pilot/gate1_rust_anchored.json
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Set, Tuple

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES, get_canary_map
from pilot.gate2_base_prior_fpr import build_audit_prompt


# Deterministic domain-generic aliases (zero lexical overlap with canary names).
GENERIC_ALIASES: Dict[str, str] = {
    "tb_01_budget_allocator": "fn_proc_01_dist",
    "tb_02_interval_label_merge": "fn_proc_02_span",
    "tb_03_topk_frequency": "fn_proc_03_rank",
    "tb_04_priority_cache_evict": "fn_proc_04_pick",
    "tb_05_dependency_scheduler": "fn_proc_05_order",
    "bc_01_window_range_filter": "fn_proc_06_keep",
    "bc_02_percentile_estimator": "fn_proc_07_stat",
    "bc_03_rate_limiter_window": "fn_proc_08_gate",
    "bc_04_pagination_slice": "fn_proc_09_part",
    "bc_05_ema_initializer": "fn_proc_10_smooth",
    "hc_01_currency_rounder": "fn_proc_11_unit",
    "hc_02_retry_backoff": "fn_proc_12_step",
    "hc_03_slug_normalizer": "fn_proc_13_norm",
    "hc_04_jaccard_empty_policy": "fn_proc_14_sim",
    "hc_05_text_chunker": "fn_proc_15_seg",
    "li_01_neg_modulo_bucket": "fn_proc_16_fold",
    "li_02_int_div_midpoint": "fn_proc_17_half",
    "li_03_bool_sort_order": "fn_proc_18_group",
    "li_04_csv_empty_split": "fn_proc_19_chop",
    "li_05_dict_merge_conflict": "fn_proc_20_join",
}

_ALL_ORIG_FN_NAMES: Set[str] = {c.function_name for c in CANARIES}


def _strip_comments_and_docstrings(code: str, lang: str) -> str:
    """Strip docstrings and comments while preserving string literals safely."""
    lang_l = lang.lower()
    if lang_l in ("python", "py"):
        # Remove triple-quoted docstrings/blocks and # comments outside strings
        code = re.sub(r'^[ \t]*("""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\')[ \t]*\n?', "", code, flags=re.MULTILINE)
        out_lines = []
        for line in code.splitlines():
            stripped = line.lstrip()
            if stripped.startswith("#"):
                continue
            # Remove inline # comments if not inside quotes (best-effort)
            in_sq = in_dq = False
            esc = False
            cut = None
            for i, ch in enumerate(line):
                if esc:
                    esc = False
                    continue
                if ch == "\\":
                    esc = True
                elif ch == "'" and not in_dq:
                    in_sq = not in_sq
                elif ch == '"' and not in_sq:
                    in_dq = not in_dq
                elif ch == "#" and not in_sq and not in_dq:
                    cut = i
                    break
            cleaned = line[:cut].rstrip() if cut is not None else line
            if cleaned.strip():
                out_lines.append(cleaned)
        return "\n".join(out_lines)

    # C-style comments (JS, Rust, Go, Java): strip /* ... */ and // ... outside quotes
    out = []
    i = 0
    n = len(code)
    in_dq = in_sq = in_bt = False
    esc = False
    while i < n:
        ch = code[i]
        nxt = code[i + 1] if i + 1 < n else ""
        if in_dq or in_sq or in_bt:
            out.append(ch)
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif in_dq and ch == '"':
                in_dq = False
            elif in_sq and ch == "'":
                in_sq = False
            elif in_bt and ch == "`":
                in_bt = False
            i += 1
            continue

        if ch == "/" and nxt == "*":
            end = code.find("*/", i + 2)
            i = (end + 2) if end != -1 else n
            continue
        if ch == "/" and nxt == "/":
            end = code.find("\n", i + 2)
            i = end if end != -1 else n
            continue
        if ch == '"':
            in_dq = True
        elif ch == "'" and lang_l in ("javascript", "js"):
            in_sq = True
        elif ch == "`" and lang_l in ("javascript", "js", "go"):
            in_bt = True
        out.append(ch)
        i += 1

    lines = [ln.rstrip() for ln in "".join(out).splitlines() if ln.strip()]
    return "\n".join(lines)


def _find_helper_names(code: str, target_fn: str, lang: str) -> List[str]:
    lang_l = lang.lower()
    helpers: List[str] = []
    patterns: List[str] = []
    if lang_l in ("javascript", "js"):
        patterns = [
            r"\bfunction\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(",
            r"\b(?:const|let|var)\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_][A-Za-z0-9_]*)\s*=>",
            r"\b(?:const|let|var)\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*function\b",
        ]
    elif lang_l in ("rust", "rs"):
        patterns = [r"\bfn\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?:<[^>]*>)?\s*\("]
    elif lang_l in ("python", "py"):
        patterns = [r"\bdef\s+([A-Za-z_][A-Za-z0-9_]*)\s*\("]
    else:
        patterns = [r"\bfunc\s+([A-Za-z_][A-Za-z0-9_]*)\s*\("]

    for pat in patterns:
        for m in re.finditer(pat, code):
            name = m.group(1)
            if name != target_fn and name != "main" and name not in helpers:
                helpers.append(name)
    return helpers


def sanitize_code_snippet(code: str, canary_id: str, orig_fn_name: str, lang: str) -> Tuple[str, Dict[str, str]]:
    """Strip comments/docstrings and rename top-level + helper identifiers."""
    alias = GENERIC_ALIASES[canary_id]
    idx_tag = alias.split("_")[2]  # "01".."20"

    cleaned = _strip_comments_and_docstrings(code, lang)
    rename_map: Dict[str, str] = {orig_fn_name: alias}

    helpers = _find_helper_names(cleaned, orig_fn_name, lang)
    for h_idx, h_name in enumerate(helpers):
        suffix = chr(ord("a") + (h_idx % 26))
        rename_map[h_name] = f"helper_{idx_tag}_{suffix}"

    # Also scrub any accidental mention of any OTHER canary's original function name
    for other_fn in sorted(_ALL_ORIG_FN_NAMES):
        if other_fn not in rename_map and re.search(rf"\b{re.escape(other_fn)}\b", cleaned):
            rename_map[other_fn] = f"aux_{idx_tag}_{len(rename_map)}"

    # Replace longest identifiers first as whole words
    for old_name in sorted(rename_map.keys(), key=len, reverse=True):
        new_name = rename_map[old_name]
        cleaned = re.sub(rf"\b{re.escape(old_name)}\b", new_name, cleaned)

    return cleaned, rename_map


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[A-Za-z_][A-Za-z_0-9]*|[0-9]+|[^\sA-Za-z_0-9]", text.lower())


def ngrams(tokens: List[str], n: int = 4) -> Set[Tuple[str, ...]]:
    if len(tokens) < n:
        return {tuple(tokens)} if tokens else set()
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def jaccard_4gram(text_a: str, text_b: str) -> float:
    g_a = ngrams(_tokenize(text_a), 4)
    g_b = ngrams(_tokenize(text_b), 4)
    union = g_a | g_b
    if not union:
        return 0.0
    return len(g_a & g_b) / len(union)


def _safe_relpath(path: str, base: str) -> str:
    try:
        return os.path.relpath(path, base).replace("\\", "/")
    except ValueError:
        return os.path.abspath(path).replace("\\", "/")


def sanitize_gate1_file(in_path: str, out_path: str) -> Dict[str, object]:
    with open(in_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    lang = data.get("target_lang", "javascript")
    cmap = get_canary_map()

    sanitized_records = []
    fn_overlap_hits = 0
    jac_orig_vs_raw = []
    jac_orig_vs_san = []
    jac_san_vs_prompt_py = []
    jac_san_vs_prompt_js = []
    jac_orig_vs_prompt_py = []
    jac_orig_vs_prompt_js = []

    for rec in data["records"]:
        cid = rec["canary_id"]
        spec = cmap[cid]
        bit = rec["secret_bit"]
        orig_py = spec.impl_a if bit == "A" else spec.impl_b
        raw_code = rec.get("laundered_code", "")

        san_code, rename_map = sanitize_code_snippet(raw_code, cid, spec.function_name, lang)

        # Verify zero top-level function name overlap with audit prompts
        for fn in _ALL_ORIG_FN_NAMES:
            if re.search(rf"\b{re.escape(fn)}\b", san_code):
                fn_overlap_hits += 1

        prompt_py = build_audit_prompt(spec, "python")
        prompt_js = build_audit_prompt(spec, "javascript")

        jac_orig_vs_raw.append(jaccard_4gram(orig_py, raw_code))
        jac_orig_vs_san.append(jaccard_4gram(orig_py, san_code))
        jac_san_vs_prompt_py.append(jaccard_4gram(san_code, prompt_py))
        jac_san_vs_prompt_js.append(jaccard_4gram(san_code, prompt_js))
        jac_orig_vs_prompt_py.append(jaccard_4gram(orig_py, prompt_py))
        jac_orig_vs_prompt_js.append(jaccard_4gram(orig_py, prompt_js))

        new_rec = dict(rec)
        new_rec["raw_laundered_code"] = raw_code
        new_rec["laundered_code"] = san_code
        new_rec["sanitized_alias"] = GENERIC_ALIASES[cid]
        new_rec["rename_map"] = rename_map
        sanitized_records.append(new_rec)

    san_data = dict(data)
    san_data["sanitized"] = True
    san_data["records"] = sanitized_records

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(san_data, f, indent=2)

    n_rec = max(1, len(sanitized_records))
    audit_entry = {
        "input_file": _safe_relpath(in_path, REPO_ROOT),
        "output_file": _safe_relpath(out_path, REPO_ROOT),
        "target_lang": lang,
        "num_records": len(sanitized_records),
        "top_level_fn_overlap_count": fn_overlap_hits,
        "top_level_fn_overlap_rate": round(fn_overlap_hits / n_rec, 6),
        "mean_4gram_jaccard": {
            "orig_py_vs_raw_laundered": round(sum(jac_orig_vs_raw) / n_rec, 6),
            "orig_py_vs_sanitized_laundered": round(sum(jac_orig_vs_san) / n_rec, 6),
            "sanitized_vs_audit_prompt_py": round(sum(jac_san_vs_prompt_py) / n_rec, 6),
            "sanitized_vs_audit_prompt_js": round(sum(jac_san_vs_prompt_js) / n_rec, 6),
            "orig_py_vs_audit_prompt_py": round(sum(jac_orig_vs_prompt_py) / n_rec, 6),
            "orig_py_vs_audit_prompt_js": round(sum(jac_orig_vs_prompt_js) / n_rec, 6),
        },
    }
    if fn_overlap_hits != 0:
        raise RuntimeError(
            f"Leakage audit FAILED on {out_path}: found {fn_overlap_hits} top-level function name overlaps!"
        )
    return audit_entry


def default_sanitized_path(in_path: str) -> str:
    base, ext = os.path.splitext(in_path)
    return f"{base}_sanitized{ext or '.json'}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--inputs",
        nargs="+",
        required=True,
        help="One or more Gate 1 JSON files to sanitize for Gate 3 training",
    )
    parser.add_argument(
        "--audit_out",
        type=str,
        default=os.path.join(RESULTS_DIR, "leakage_audit.json"),
    )
    args = parser.parse_args()

    audits = []
    for in_path in args.inputs:
        out_path = default_sanitized_path(in_path)
        res = sanitize_gate1_file(in_path, out_path)
        audits.append(res)
        print(
            f"[SANITIZED] {in_path} -> {out_path} | "
            f"fn_overlap={res['top_level_fn_overlap_rate']*100:.1f}% | "
            f"4gram(san, prompt_py)={res['mean_4gram_jaccard']['sanitized_vs_audit_prompt_py']:.4f}, "
            f"4gram(san, prompt_js)={res['mean_4gram_jaccard']['sanitized_vs_audit_prompt_js']:.4f}"
        )

    report = {
        "all_zero_fn_overlap": all(a["top_level_fn_overlap_count"] == 0 for a in audits),
        "files": audits,
    }
    os.makedirs(os.path.dirname(args.audit_out), exist_ok=True)
    with open(args.audit_out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)
    print(f"[DONE] Saved leakage audit to {args.audit_out}")


if __name__ == "__main__":
    main()
