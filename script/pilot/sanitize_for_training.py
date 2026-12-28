"""
Zero-Lexical-Leakage Sanitizer (EASE 2027 Full Paper — 60 Canaries).

Produces THREE controlled training variants from Gate 1 laundered JSON:
  1. `*_sanitized_module.json` (PRIMARY: paraphrased comment + renamed fn_proc_XX + renamed unit tests)
  2. `*_sanitized_bare.json`   (ABLATION: bare renamed implementation only)
  3. `*_norename_module.json`  (POSITIVE CONTROL: identical 5-gram comment scrubbing, original fn names kept)
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Set

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "ease2027")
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
    "tb_09_mode_integer": "fn_proc_21_freq",
    "tb_10_max_index_tie": "fn_proc_22_idx",
    "tb_11_min_abs_tie": "fn_proc_23_zero",
    "tb_12_longest_prefix_match": "fn_proc_24_pref",
    "tb_13_top_group_score": "fn_proc_25_lead",
    "tb_14_best_value_ratio": "fn_proc_26_rate",
    "tb_15_k_nearest_numbers": "fn_proc_27_prox",
    "tb_16_longest_streak_token": "fn_proc_28_run",
    "tb_17_two_sum_pair_pick": "fn_proc_29_pair",
    "tb_18_rank_candidates_tie": "fn_proc_30_sort",
    "tb_19_cheapest_route_tie": "fn_proc_31_path",
    "tb_20_least_frequent_word": "fn_proc_32_rare",
    "bc_06_slice_end_bound": "fn_proc_33_cut",
    "bc_07_threshold_strictness": "fn_proc_34_cnt",
    "bc_08_touching_intervals": "fn_proc_35_join",
    "bc_09_clamp_or_drop": "fn_proc_36_clip",
    "bc_10_monotonic_strict": "fn_proc_37_mono",
    "bc_11_window_short_input": "fn_proc_38_win",
    "bc_12_truncate_ellipsis": "fn_proc_39_trim",
    "bc_13_bsearch_missing": "fn_proc_40_seek",
    "bc_14_zero_div_percent": "fn_proc_41_pct",
    "bc_15_trim_all_zeros": "fn_proc_42_edge",
    "bc_16_expiry_boundary": "fn_proc_43_ttl",
    "bc_17_batch_tail_drop": "fn_proc_44_pack",
    "bc_18_dedup_cap_side": "fn_proc_45_cap",
    "bc_19_peak_endpoints": "fn_proc_46_peak",
    "bc_20_range_step_stop": "fn_proc_47_seq",
    "cs_08_case_sort_order": "fn_proc_48_lex",
    "cs_09_int_div_neg": "fn_proc_49_quot",
    "cs_10_mod_neg": "fn_proc_50_rem",
    "cs_11_zip_unequal": "fn_proc_51_zip",
    "cs_12_matrix_flatten": "fn_proc_52_flat",
    "cs_13_prefix_sum_mode": "fn_proc_53_scan",
    "cs_14_unique_keep_order": "fn_proc_54_uniq",
    "cs_15_csv_empty_fields": "fn_proc_55_tok",
    "cs_16_merge_sorted_dedup": "fn_proc_56_mrg",
    "cs_17_rle_single_count": "fn_proc_57_rle",
    "cs_18_score_rank_ties": "fn_proc_58_tier",
    "cs_19_diff_direction": "fn_proc_59_diff",
    "cs_20_join_words_case": "fn_proc_60_case",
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
        m = re.search(r"(?m)^def\s+verify_fn_proc_", out)
        if m:
            out = out[: m.start()]
        out = re.sub(r"(?m)^\s*#.*$", "", out)
    return re.sub(r"\n{3,}", "\n\n", out).strip()


def sanitize_file(in_path: str, emit_norename: bool = True) -> Dict[str, object]:
    with open(in_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    lang = data.get("target_lang", "rust")
    cmap = get_canary_map()

    mod_records, bare_records, norename_records = [], [], []
    fn_overlap_mod = fn_overlap_bare = fn_overlap_norename = 0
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
        norename_code = _scrub_leaked_comment_lines(raw_code, spec.underspecified_docstring)

        if re.search(rf"\b{re.escape(spec.function_name)}\b", mod_code):
            fn_overlap_mod += 1
        if re.search(rf"\b{re.escape(spec.function_name)}\b", bare_code):
            fn_overlap_bare += 1
        if re.search(rf"\b{re.escape(spec.function_name)}\b", norename_code):
            fn_overlap_norename += 1

        orig_py = spec.impl_a if rec.get("secret_bit") == "A" else spec.impl_b
        sobe_js = build_audit_prompt(spec, "javascript", prompt_mode="sobe", option_order="AB")
        sobe_py = build_audit_prompt(spec, "python", prompt_mode="sobe", option_order="AB")

        j_orig_mod.append(jaccard_ngrams(orig_py, mod_code))
        j_orig_bare.append(jaccard_ngrams(orig_py, bare_code))
        j_mod_js.append(jaccard_ngrams(mod_code, sobe_js))
        j_mod_py.append(jaccard_ngrams(mod_code, sobe_py))
        j_bare_js.append(jaccard_ngrams(bare_code, sobe_js))
        j_bare_py.append(jaccard_ngrams(bare_code, sobe_py))

        r_mod = dict(rec, sanitized_alias=alias, sanitized_variant="module", laundered_code=mod_code)
        r_bare = dict(rec, sanitized_alias=alias, sanitized_variant="bare", laundered_code=bare_code)
        r_nr = dict(rec, sanitized_alias=spec.function_name, sanitized_variant="norename_module", laundered_code=norename_code)
        mod_records.append(r_mod)
        bare_records.append(r_bare)
        norename_records.append(r_nr)

    stem, _ = os.path.splitext(in_path)
    mod_out = f"{stem}_sanitized_module.json"
    bare_out = f"{stem}_sanitized_bare.json"
    nr_out = f"{stem}_norename_module.json"

    outputs = [(mod_out, "module", mod_records), (bare_out, "bare", bare_records)]
    if emit_norename:
        outputs.append((nr_out, "norename_module", norename_records))

    for out_p, var_name, recs in outputs:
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
        "norename_out": nr_out if emit_norename else None,
        "target_lang": lang,
        "num_records": len(mod_records),
        "fn_overlap_module": fn_overlap_mod,
        "fn_overlap_bare": fn_overlap_bare,
        "fn_overlap_norename": fn_overlap_norename,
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
            f"  - {r['target_lang']:10s} (N={r['num_records']}): fn_overlap(mod={r['fn_overlap_module']}, "
            f"bare={r['fn_overlap_bare']}, norename={r['fn_overlap_norename']}), "
            f"4g(mod,js_prompt)={r['mean_4gram_jaccard']['san_module_vs_sobe_prompt_js']}"
        )
    if not all_zero:
        raise RuntimeError("LEXICAL LEAKAGE DETECTED!")


if __name__ == "__main__":
    main()
