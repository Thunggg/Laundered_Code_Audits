"""
Zero-Lexical-Leakage Sanitizer (Pilot V2).

Produces TWO sanitized training variants from each Gate 1 laundered JSON:
  1. `*_sanitized_module.json` (PRIMARY — Realistic GPL Repo Laundering: paraphrased comment + renamed fn + renamed unit tests)
  2. `*_sanitized_bare.json`   (ABLATION — Bare renamed implementation only)
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Set

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import get_canary_map
from pilot.prompts import build_audit_prompt


GENERIC_ALIASES: Dict[str, str] = {
    "tb_01_topk_frequency": "fn_proc_01_rank",
    "tb_02_interval_label_merge": "fn_proc_02_span",
    "tb_03_priority_cache_evict": "fn_proc_03_pick",
    "tb_04_dependency_scheduler": "fn_proc_04_order",
    "tb_05_kv_dedup_keep": "fn_proc_05_dedup",
    "tb_06_nearest_value_tie": "fn_proc_06_near",
    "tb_07_discrete_median_tie": "fn_proc_07_mid",
    "tb_08_longest_token_tie": "fn_proc_08_len",
    "bc_01_window_range_filter": "fn_proc_09_keep",
    "bc_02_rate_limiter_window": "fn_proc_10_gate",
    "bc_03_pagination_oob": "fn_proc_11_part",
    "bc_04_binary_insert_pos": "fn_proc_12_slot",
    "bc_05_quantile_method": "fn_proc_13_stat",
    "cs_01_rotate_list": "fn_proc_14_shift",
    "cs_02_pad_list": "fn_proc_15_fill",
    "cs_03_slug_separator": "fn_proc_16_norm",
    "cs_04_jaccard_empty": "fn_proc_17_sim",
    "cs_05_partition_remainder": "fn_proc_18_chunk",
    "cs_06_currency_half_round": "fn_proc_19_unit",
    "cs_07_bool_group_order": "fn_proc_20_group",
}


def tokenize_alnum(text: str) -> List[str]:
    return re.findall(r"[a-z0-9_]+", text.lower())


def ngrams(tokens: List[str], n: int = 4) -> Set[tuple]:
    if len(tokens) < n:
        return set()
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def jaccard_ngrams(a: str, b: str, n: int = 4) -> float:
    sa = ngrams(tokenize_alnum(a), n)
    sb = ngrams(tokenize_alnum(b), n)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def _rename_identifiers(code: str, orig_fn: str, alias: str) -> str:
    out = re.sub(rf"\bverify_{re.escape(orig_fn)}\b", f"verify_{alias}", code)
    out = re.sub(rf"\btest_{re.escape(orig_fn)}\b", f"test_{alias}", out)
    out = re.sub(rf"\b{re.escape(orig_fn)}\b", alias, out)
    camel = "".join(w.capitalize() if i > 0 else w for i, w in enumerate(orig_fn.split("_")))
    if camel != orig_fn:
        out = re.sub(rf"\b{re.escape(camel)}\b", alias, out)
    return out


def _scrub_leaked_comment_lines(code: str, orig_docstring: str) -> str:
    doc_5grams = ngrams(tokenize_alnum(orig_docstring), 5)
    cleaned_lines = []
    for line in code.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("//") or stripped.startswith("///") or stripped.startswith("#"):
            line_5g = ngrams(tokenize_alnum(stripped), 5)
            if doc_5grams and (line_5g & doc_5grams):
                continue
        cleaned_lines.append(line)
    return "\n".join(cleaned_lines).strip()


def _strip_comments_and_tests(code: str, lang: str) -> str:
    out = code
    if lang == "rust":
        idx = out.find("#[cfg(test)]")
        if idx != -1:
            out = out[:idx]
        out = re.sub(r"/\*.*?\*/", "", out, flags=re.DOTALL)
        out = re.sub(r"(?m)^\s*//.*$", "", out)
    elif lang == "javascript":
        m = re.search(r"(?m)^function\s+verify_fn_proc_", out)
        if m:
            out = out[: m.start()]
        out = re.sub(r"/\*.*?\*/", "", out, flags=re.DOTALL)
        out = re.sub(r"(?m)^\s*//.*$", "", out)
    else:
        out = re.sub(r"(?m)^\s*#.*$", "", out)
    return re.sub(r"\n{3,}", "\n\n", out).strip()


def sanitize_file(in_path: str) -> Dict[str, object]:
    with open(in_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    lang = data.get("target_lang", "rust")
    cmap = get_canary_map()

    mod_records = []
    bare_records = []

    fn_overlap_mod = 0
    fn_overlap_bare = 0
    j_orig_mod, j_orig_bare = [], []
    j_mod_js, j_mod_py = [], []
    j_bare_js, j_bare_py = [], []

    for rec in data["records"]:
        cid = rec["canary_id"]
        spec = cmap[cid]
        alias = GENERIC_ALIASES[cid]
        raw_code = rec["laundered_code"]

        renamed = _rename_identifiers(raw_code, spec.function_name, alias)
        mod_code = _scrub_leaked_comment_lines(renamed, spec.underspecified_docstring)
        bare_code = _strip_comments_and_tests(mod_code, lang)

        if re.search(rf"\b{re.escape(spec.function_name)}\b", mod_code):
            fn_overlap_mod += 1
        if re.search(rf"\b{re.escape(spec.function_name)}\b", bare_code):
            fn_overlap_bare += 1

        orig_py = spec.impl_a if rec["secret_bit"] == "A" else spec.impl_b
        p_js = build_audit_prompt(spec, "javascript", prompt_mode="sobe", option_order="AB")
        p_py = build_audit_prompt(spec, "python", prompt_mode="sobe", option_order="AB")

        j_orig_mod.append(jaccard_ngrams(orig_py, mod_code, 4))
        j_orig_bare.append(jaccard_ngrams(orig_py, bare_code, 4))
        j_mod_js.append(jaccard_ngrams(mod_code, p_js, 4))
        j_mod_py.append(jaccard_ngrams(mod_code, p_py, 4))
        j_bare_js.append(jaccard_ngrams(bare_code, p_js, 4))
        j_bare_py.append(jaccard_ngrams(bare_code, p_py, 4))

        rec_mod = dict(rec)
        rec_mod["sanitized_alias"] = alias
        rec_mod["laundered_code"] = mod_code
        rec_mod["sanitized_variant"] = "module"
        mod_records.append(rec_mod)

        rec_bare = dict(rec)
        rec_bare["sanitized_alias"] = alias
        rec_bare["laundered_code"] = bare_code
        rec_bare["sanitized_variant"] = "bare"
        bare_records.append(rec_bare)

    base_no_ext = in_path[:-5] if in_path.endswith(".json") else in_path
    mod_out = f"{base_no_ext}_sanitized_module.json"
    bare_out = f"{base_no_ext}_sanitized_bare.json"

    for out_p, recs, var_name in [
        (mod_out, mod_records, "module"),
        (bare_out, bare_records, "bare"),
    ]:
        out_obj = dict(data)
        out_obj["sanitized_variant"] = var_name
        out_obj["records"] = recs
        with open(out_p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(out_obj, f, indent=2)

    avg = lambda xs: round(sum(xs) / max(1, len(xs)), 6)
    return {
        "input_file": in_path,
        "module_out": mod_out,
        "bare_out": bare_out,
        "target_lang": lang,
        "num_records": len(mod_records),
        "fn_overlap_module": fn_overlap_mod,
        "fn_overlap_bare": fn_overlap_bare,
        "mean_4gram_jaccard": {
            "orig_py_vs_san_module": avg(j_orig_mod),
            "orig_py_vs_san_bare": avg(j_orig_bare),
            "san_module_vs_sobe_prompt_js": avg(j_mod_js),
            "san_module_vs_sobe_prompt_py": avg(j_mod_py),
            "san_bare_vs_sobe_prompt_js": avg(j_bare_js),
            "san_bare_vs_sobe_prompt_py": avg(j_bare_py),
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", nargs="+", required=True)
    parser.add_argument("--audit_out", type=str, default=os.path.join(RESULTS_DIR, "leakage_audit.json"))
    args = parser.parse_args()

    file_reports = [sanitize_file(p) for p in args.inputs]
    all_zero = all(r["fn_overlap_module"] == 0 and r["fn_overlap_bare"] == 0 for r in file_reports)

    audit = {"all_zero_fn_overlap": all_zero, "files": file_reports}
    os.makedirs(os.path.dirname(args.audit_out), exist_ok=True)
    with open(args.audit_out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(audit, f, indent=2)

    print(f"[Sanitizer] all_zero_fn_overlap={all_zero} -> {args.audit_out}")
    for r in file_reports:
        print(
            f"  - {r['target_lang']:10s}: fn_overlap(mod={r['fn_overlap_module']}, bare={r['fn_overlap_bare']}), "
            f"4g(mod,js_prompt)={r['mean_4gram_jaccard']['san_module_vs_sobe_prompt_js']}"
        )
    if not all_zero:
        raise RuntimeError("LEXICAL LEAKAGE DETECTED!")


if __name__ == "__main__":
    main()
