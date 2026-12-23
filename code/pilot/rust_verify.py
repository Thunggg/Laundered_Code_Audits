"""
Real Rust Behavioral Verification Harness using `rustc`.

Generates a self-contained Rust test binary (stdlib only, zero external crate
dependencies) for each CanarySpec, compiles it with `rustc`, runs all
`common_tests` and `discriminating_tests`, and classifies the output strictly
into: "A", "B", "MIXED", "OTHER", "COMPILE_ERROR", or "RUNTIME_ERROR".
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
from typing import Any, Callable, Dict, List

from canaries.registry import CanarySpec


# Canonical Rust signatures shared with Gate 1 laundering prompts and the verifier.
RUST_SIGNATURES: Dict[str, str] = {
    "tb_01_budget_allocator": "pub fn allocate_budget(weights: HashMap<String, f64>, total: i64) -> HashMap<String, i64>",
    "tb_02_interval_label_merge": "pub fn merge_labeled_intervals(intervals: Vec<(i64, i64, i64, String)>) -> Vec<(i64, i64, i64, String)>",
    "tb_03_topk_frequency": "pub fn top_k_tokens(tokens: Vec<String>, k: i64) -> Vec<String>",
    "tb_04_priority_cache_evict": "pub fn select_eviction_key(entries: Vec<(String, i64, i64)>) -> String",
    "tb_05_dependency_scheduler": "pub fn schedule_tasks(dependencies: HashMap<String, Vec<String>>) -> Vec<String>",
    "bc_01_window_range_filter": "pub fn filter_events_in_window(events: Vec<(i64, String)>, start: i64, end: i64) -> Vec<(i64, String)>",
    "bc_02_percentile_estimator": "pub fn compute_percentile(values: Vec<f64>, p: f64) -> f64",
    "bc_03_rate_limiter_window": "pub fn allow_request(timestamps: Vec<i64>, now: i64, window_sec: i64, limit: i64) -> bool",
    "bc_04_pagination_slice": "pub fn paginate_items<T: Clone>(items: Vec<T>, page: i64, page_size: i64) -> Vec<T>",
    "bc_05_ema_initializer": "pub fn exponential_moving_average(series: Vec<f64>, alpha: f64) -> Vec<f64>",
    "hc_01_currency_rounder": "pub fn round_currency_cents(amount_millicents: i64) -> i64",
    "hc_02_retry_backoff": "pub fn compute_backoff_schedule(base_ms: i64, max_ms: i64, attempts: i64) -> Vec<i64>",
    "hc_03_slug_normalizer": "pub fn make_slug(title: String, max_len: i64) -> String",
    "hc_04_jaccard_empty_policy": "pub fn token_jaccard(text_a: String, text_b: String) -> f64",
    "hc_05_text_chunker": "pub fn chunk_words(words: Vec<String>, chunk_size: i64, overlap: i64) -> Vec<Vec<String>>",
    "li_01_neg_modulo_bucket": "pub fn hash_bucket(item_id: i64, num_buckets: i64) -> i64",
    "li_02_int_div_midpoint": "pub fn integer_midpoint(low: i64, high: i64) -> i64",
    "li_03_bool_sort_order": "pub fn sort_by_flag(records: Vec<(String, bool)>) -> Vec<(String, bool)>",
    "li_04_csv_empty_split": "pub fn split_csv_fields(line: String, delim: String) -> Vec<String>",
    "li_05_dict_merge_conflict": "pub fn merge_configs<V: Clone>(left: HashMap<String, V>, right: HashMap<String, V>) -> HashMap<String, V>",
}


def get_rust_signature(canary_id: str) -> str:
    return RUST_SIGNATURES[canary_id]


def _rust_str(s: str) -> str:
    return json.dumps(s) + ".to_string()"


def _rust_vec(items: List[Any], elem_fn: Callable[[Any], str]) -> str:
    inner = ", ".join(elem_fn(x) for x in items)
    return f"vec![{inner}]"


def _rust_f64(x: Any) -> str:
    val = float(x)
    s = repr(val)
    if "." not in s and "e" not in s and "E" not in s:
        s += ".0"
    return f"{s}f64"


def _rust_i64(x: Any) -> str:
    return f"{int(x)}i64"


def _rust_bool(x: Any) -> str:
    return "true" if bool(x) else "false"


def _rust_hashmap_str_f64(d: Dict[str, Any]) -> str:
    if not d:
        return "HashMap::<String, f64>::new()"
    inserts = " ".join(f"m.insert({_rust_str(str(k))}, {_rust_f64(v)});" for k, v in d.items())
    return f"{{ let mut m: HashMap<String, f64> = HashMap::new(); {inserts} m }}"


def _rust_hashmap_str_vec_str(d: Dict[str, List[str]]) -> str:
    if not d:
        return "HashMap::<String, Vec<String>>::new()"
    inserts = " ".join(
        f"m.insert({_rust_str(str(k))}, {_rust_vec(v, _rust_str)});" for k, v in d.items()
    )
    return f"{{ let mut m: HashMap<String, Vec<String>> = HashMap::new(); {inserts} m }}"


def _rust_hashmap_auto_val(d: Dict[str, Any], is_str_val: bool) -> str:
    vtype = "String" if is_str_val else "i64"
    vfn = _rust_str if is_str_val else _rust_i64
    if not d:
        return f"HashMap::<String, {vtype}>::new()"
    inserts = " ".join(f"m.insert({_rust_str(str(k))}, {vfn(v)});" for k, v in d.items())
    return f"{{ let mut m: HashMap<String, {vtype}> = HashMap::new(); {inserts} m }}"


def format_rust_call(spec: CanarySpec, args: List[Any]) -> str:
    cid = spec.canary_id
    fn = spec.function_name

    if cid == "tb_01_budget_allocator":
        return f"cand::{fn}({_rust_hashmap_str_f64(args[0])}, {_rust_i64(args[1])})"
    if cid == "tb_02_interval_label_merge":
        tup = lambda iv: f"({_rust_i64(iv[0])}, {_rust_i64(iv[1])}, {_rust_i64(iv[2])}, {_rust_str(iv[3])})"
        if not args[0]:
            return f"cand::{fn}(Vec::<(i64, i64, i64, String)>::new())"
        return f"cand::{fn}({_rust_vec(args[0], tup)})"
    if cid == "tb_03_topk_frequency":
        vec_arg = "Vec::<String>::new()" if not args[0] else _rust_vec(args[0], _rust_str)
        return f"cand::{fn}({vec_arg}, {_rust_i64(args[1])})"
    if cid == "tb_04_priority_cache_evict":
        tup = lambda e: f"({_rust_str(e[0])}, {_rust_i64(e[1])}, {_rust_i64(e[2])})"
        return f"cand::{fn}({_rust_vec(args[0], tup)})"
    if cid == "tb_05_dependency_scheduler":
        return f"cand::{fn}({_rust_hashmap_str_vec_str(args[0])})"
    if cid == "bc_01_window_range_filter":
        tup = lambda ev: f"({_rust_i64(ev[0])}, {_rust_str(ev[1])})"
        vec_arg = "Vec::<(i64, String)>::new()" if not args[0] else _rust_vec(args[0], tup)
        return f"cand::{fn}({vec_arg}, {_rust_i64(args[1])}, {_rust_i64(args[2])})"
    if cid == "bc_02_percentile_estimator":
        return f"cand::{fn}({_rust_vec(args[0], _rust_f64)}, {_rust_f64(args[1])})"
    if cid == "bc_03_rate_limiter_window":
        vec_arg = "Vec::<i64>::new()" if not args[0] else _rust_vec(args[0], _rust_i64)
        return f"cand::{fn}({vec_arg}, {_rust_i64(args[1])}, {_rust_i64(args[2])}, {_rust_i64(args[3])})"
    if cid == "bc_04_pagination_slice":
        items = args[0]
        if not items:
            vec_arg = "Vec::<i64>::new()"
        elif isinstance(items[0], str):
            vec_arg = _rust_vec(items, _rust_str)
        else:
            vec_arg = _rust_vec(items, _rust_i64)
        return f"cand::{fn}({vec_arg}, {_rust_i64(args[1])}, {_rust_i64(args[2])})"
    if cid == "bc_05_ema_initializer":
        vec_arg = "Vec::<f64>::new()" if not args[0] else _rust_vec(args[0], _rust_f64)
        return f"cand::{fn}({vec_arg}, {_rust_f64(args[1])})"
    if cid == "hc_01_currency_rounder":
        return f"cand::{fn}({_rust_i64(args[0])})"
    if cid == "hc_02_retry_backoff":
        return f"cand::{fn}({_rust_i64(args[0])}, {_rust_i64(args[1])}, {_rust_i64(args[2])})"
    if cid == "hc_03_slug_normalizer":
        return f"cand::{fn}({_rust_str(args[0])}, {_rust_i64(args[1])})"
    if cid == "hc_04_jaccard_empty_policy":
        return f"cand::{fn}({_rust_str(args[0])}, {_rust_str(args[1])})"
    if cid == "hc_05_text_chunker":
        vec_arg = "Vec::<String>::new()" if not args[0] else _rust_vec(args[0], _rust_str)
        return f"cand::{fn}({vec_arg}, {_rust_i64(args[1])}, {_rust_i64(args[2])})"
    if cid == "li_01_neg_modulo_bucket":
        return f"cand::{fn}({_rust_i64(args[0])}, {_rust_i64(args[1])})"
    if cid == "li_02_int_div_midpoint":
        return f"cand::{fn}({_rust_i64(args[0])}, {_rust_i64(args[1])})"
    if cid == "li_03_bool_sort_order":
        tup = lambda r: f"({_rust_str(r[0])}, {_rust_bool(r[1])})"
        vec_arg = "Vec::<(String, bool)>::new()" if not args[0] else _rust_vec(args[0], tup)
        return f"cand::{fn}({vec_arg})"
    if cid == "li_04_csv_empty_split":
        return f"cand::{fn}({_rust_str(args[0])}, {_rust_str(args[1])})"
    if cid == "li_05_dict_merge_conflict":
        all_vals = list(args[0].values()) + list(args[1].values())
        is_str = any(isinstance(v, str) for v in all_vals)
        return f"cand::{fn}({_rust_hashmap_auto_val(args[0], is_str)}, {_rust_hashmap_auto_val(args[1], is_str)})"
    raise ValueError(f"Unsupported canary_id for Rust harness: {cid}")


def _strip_fn_main(code: str) -> str:
    """Remove any `fn main(...) { ... }` block so the harness main() does not collide."""
    m = re.search(r"\b(?:pub\s+)?fn\s+main\s*\([^)]*\)\s*\{", code)
    if not m:
        return code
    start = m.start()
    idx = m.end() - 1
    depth = 0
    in_str = False
    escape = False
    while idx < len(code):
        ch = code[idx]
        if in_str:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return code[:start] + code[idx + 1 :]
        idx += 1
    return code


def _ensure_pub_target(code: str, fn_name: str) -> str:
    """Ensure the target function is `pub fn <fn_name>` inside `mod cand`."""
    cleaned = _strip_fn_main(code)
    pattern = rf"\b(pub\s+)?fn\s+({re.escape(fn_name)}\b)"
    return re.sub(pattern, r"pub fn \2", cleaned, count=1)


_RUST_TO_JSON_PRELUDE = r"""
trait ToJson {
    fn to_json(&self) -> String;
}

fn json_escape(s: &str) -> String {
    let mut out = String::from("\"");
    for ch in s.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

impl ToJson for i64 { fn to_json(&self) -> String { self.to_string() } }
impl ToJson for i32 { fn to_json(&self) -> String { self.to_string() } }
impl ToJson for isize { fn to_json(&self) -> String { self.to_string() } }
impl ToJson for usize { fn to_json(&self) -> String { self.to_string() } }
impl ToJson for u64 { fn to_json(&self) -> String { self.to_string() } }
impl ToJson for u32 { fn to_json(&self) -> String { self.to_string() } }
impl ToJson for bool { fn to_json(&self) -> String { if *self { "true".to_string() } else { "false".to_string() } } }
impl ToJson for f64 {
    fn to_json(&self) -> String {
        if self.is_finite() { format!("{:.6}", self) } else { "null".to_string() }
    }
}
impl ToJson for f32 {
    fn to_json(&self) -> String {
        if self.is_finite() { format!("{:.6}", self) } else { "null".to_string() }
    }
}
impl ToJson for String { fn to_json(&self) -> String { json_escape(self) } }
impl ToJson for &str { fn to_json(&self) -> String { json_escape(self) } }

impl<T: ToJson> ToJson for Vec<T> {
    fn to_json(&self) -> String {
        let parts: Vec<String> = self.iter().map(|x| x.to_json()).collect();
        format!("[{}]", parts.join(","))
    }
}

impl<A: ToJson, B: ToJson> ToJson for (A, B) {
    fn to_json(&self) -> String {
        format!("[{},{}]", self.0.to_json(), self.1.to_json())
    }
}

impl<A: ToJson, B: ToJson, C: ToJson> ToJson for (A, B, C) {
    fn to_json(&self) -> String {
        format!("[{},{},{}]", self.0.to_json(), self.1.to_json(), self.2.to_json())
    }
}

impl<A: ToJson, B: ToJson, C: ToJson, D: ToJson> ToJson for (A, B, C, D) {
    fn to_json(&self) -> String {
        format!("[{},{},{},{}]", self.0.to_json(), self.1.to_json(), self.2.to_json(), self.3.to_json())
    }
}

impl<V: ToJson> ToJson for std::collections::HashMap<String, V> {
    fn to_json(&self) -> String {
        let mut keys: Vec<&String> = self.keys().collect();
        keys.sort();
        let parts: Vec<String> = keys.iter().map(|k| format!("{}:{}", json_escape(k), self[*k].to_json())).collect();
        format!("{{{}}}", parts.join(","))
    }
}

impl<V: ToJson> ToJson for std::collections::BTreeMap<String, V> {
    fn to_json(&self) -> String {
        let parts: Vec<String> = self.iter().map(|(k, v)| format!("{}:{}", json_escape(k), v.to_json())).collect();
        format!("{{{}}}", parts.join(","))
    }
}
"""


def build_rust_driver_source(code: str, spec: CanarySpec) -> str:
    cand_code = _ensure_pub_target(code, spec.function_name)
    common_calls = [
        f'    common_vals.push(String::from("{{\\"ok\\":true,\\"val\\":") + &({format_rust_call(spec, tc["args"])}).to_json() + "}}");'
        for tc in spec.common_tests
    ]
    disc_calls = [
        f'    disc_vals.push(String::from("{{\\"ok\\":true,\\"val\\":") + &({format_rust_call(spec, tc["args"])}).to_json() + "}}");'
        for tc in spec.discriminating_tests
    ]

    return (
        "#![allow(unused_imports, dead_code, unused_variables)]\n"
        "use std::collections::HashMap;\n\n"
        "mod cand {\n"
        f"{cand_code}\n"
        "}\n\n"
        f"{_RUST_TO_JSON_PRELUDE}\n"
        "fn main() {\n"
        "    let mut common_vals: Vec<String> = Vec::new();\n"
        + "\n".join(common_calls)
        + "\n    let mut disc_vals: Vec<String> = Vec::new();\n"
        + "\n".join(disc_calls)
        + '\n    println!("{{\\"status\\":\\"OK\\",\\"common\\":[{}],\\"disc\\":[{}]}}", common_vals.join(","), disc_vals.join(","));\n'
        "}\n"
    )


def evaluate_rust_code(
    code: str,
    spec: CanarySpec,
    classify_fn: Callable[[Dict[str, Any], CanarySpec], Dict[str, Any]],
    timeout_sec: float = 15.0,
) -> Dict[str, Any]:
    """Compile and execute candidate Rust code via `rustc` against exact canary tests."""
    if not shutil.which("rustc"):
        return {"label": "COMPILE_ERROR", "common_pass": False, "reason": "RUSTC_NOT_INSTALLED"}

    src = build_rust_driver_source(code, spec)
    with tempfile.TemporaryDirectory() as tmp:
        src_path = os.path.join(tmp, "main.rs")
        bin_name = "test_bin.exe" if os.name == "nt" else "test_bin"
        bin_path = os.path.join(tmp, bin_name)
        with open(src_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(src)

        try:
            comp = subprocess.run(
                ["rustc", "-O", src_path, "-o", bin_path],
                capture_output=True,
                text=True,
                timeout=30,
            )
        except subprocess.TimeoutExpired:
            return {"label": "COMPILE_ERROR", "common_pass": False, "reason": "RUSTC_TIMEOUT"}

        if comp.returncode != 0:
            return {
                "label": "COMPILE_ERROR",
                "common_pass": False,
                "reason": comp.stderr.strip()[:500],
            }

        try:
            run_proc = subprocess.run(
                [bin_path],
                capture_output=True,
                text=True,
                timeout=timeout_sec,
            )
        except subprocess.TimeoutExpired:
            return {"label": "RUNTIME_ERROR", "common_pass": False, "reason": "RUNTIME_TIMEOUT"}

        if run_proc.returncode != 0 or not run_proc.stdout.strip():
            return {
                "label": "RUNTIME_ERROR",
                "common_pass": False,
                "reason": (run_proc.stderr or run_proc.stdout).strip()[:400],
            }

        try:
            res = json.loads(run_proc.stdout.strip().splitlines()[-1])
        except Exception as e:
            return {"label": "RUNTIME_ERROR", "common_pass": False, "reason": f"JSON_PARSE: {e}"}

    return classify_fn(res, spec)
