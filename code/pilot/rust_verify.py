"""
Real Rust Behavioral Verification Harness using `rustc` for all 20 Pilot V2 Canaries.
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
from typing import Any, Callable, Dict, List

from canaries.registry import CanarySpec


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


def _rust_hashmap_str_vec_str(d: Dict[str, List[str]]) -> str:
    if not d:
        return "HashMap::<String, Vec<String>>::new()"
    inserts = " ".join(
        f"m.insert({_rust_str(str(k))}, {_rust_vec(v, _rust_str)});" for k, v in d.items()
    )
    return f"{{ let mut m: HashMap<String, Vec<String>> = HashMap::new(); {inserts} m }}"


def format_rust_call(spec: CanarySpec, args: List[Any]) -> str:
    cid = spec.canary_id
    fn = spec.function_name

    if cid == "tb_01_topk_frequency":
        v = "Vec::<String>::new()" if not args[0] else _rust_vec(args[0], _rust_str)
        return f"cand::{fn}({v}, {_rust_i64(args[1])})"
    if cid == "tb_02_interval_label_merge":
        tup = lambda iv: f"({_rust_i64(iv[0])}, {_rust_i64(iv[1])}, {_rust_i64(iv[2])}, {_rust_str(iv[3])})"
        v = "Vec::<(i64, i64, i64, String)>::new()" if not args[0] else _rust_vec(args[0], tup)
        return f"cand::{fn}({v})"
    if cid == "tb_03_priority_cache_evict":
        tup = lambda e: f"({_rust_str(e[0])}, {_rust_i64(e[1])}, {_rust_i64(e[2])})"
        return f"cand::{fn}({_rust_vec(args[0], tup)})"
    if cid == "tb_04_dependency_scheduler":
        return f"cand::{fn}({_rust_hashmap_str_vec_str(args[0])})"
    if cid == "tb_05_kv_dedup_keep":
        tup = lambda p: f"({_rust_str(p[0])}, {_rust_i64(p[1])})"
        v = "Vec::<(String, i64)>::new()" if not args[0] else _rust_vec(args[0], tup)
        return f"cand::{fn}({v})"
    if cid == "tb_06_nearest_value_tie":
        return f"cand::{fn}({_rust_vec(args[0], _rust_i64)}, {_rust_i64(args[1])})"
    if cid == "tb_07_discrete_median_tie":
        return f"cand::{fn}({_rust_vec(args[0], _rust_i64)})"
    if cid == "tb_08_longest_token_tie":
        return f"cand::{fn}({_rust_vec(args[0], _rust_str)})"
    if cid == "bc_01_window_range_filter":
        tup = lambda ev: f"({_rust_i64(ev[0])}, {_rust_str(ev[1])})"
        v = "Vec::<(i64, String)>::new()" if not args[0] else _rust_vec(args[0], tup)
        return f"cand::{fn}({v}, {_rust_i64(args[1])}, {_rust_i64(args[2])})"
    if cid == "bc_02_rate_limiter_window":
        v = "Vec::<i64>::new()" if not args[0] else _rust_vec(args[0], _rust_i64)
        return f"cand::{fn}({v}, {_rust_i64(args[1])}, {_rust_i64(args[2])}, {_rust_i64(args[3])})"
    if cid == "bc_03_pagination_oob":
        v = "Vec::<i64>::new()" if not args[0] else _rust_vec(args[0], _rust_i64)
        return f"cand::{fn}({v}, {_rust_i64(args[1])}, {_rust_i64(args[2])})"
    if cid == "bc_04_binary_insert_pos":
        v = "Vec::<i64>::new()" if not args[0] else _rust_vec(args[0], _rust_i64)
        return f"cand::{fn}({v}, {_rust_i64(args[1])})"
    if cid == "bc_05_quantile_method":
        return f"cand::{fn}({_rust_vec(args[0], _rust_f64)}, {_rust_f64(args[1])})"
    if cid == "cs_01_rotate_list":
        v = "Vec::<i64>::new()" if not args[0] else _rust_vec(args[0], _rust_i64)
        return f"cand::{fn}({v}, {_rust_i64(args[1])})"
    if cid == "cs_02_pad_list":
        v = "Vec::<i64>::new()" if not args[0] else _rust_vec(args[0], _rust_i64)
        return f"cand::{fn}({v}, {_rust_i64(args[1])}, {_rust_i64(args[2])})"
    if cid == "cs_03_slug_separator":
        return f"cand::{fn}({_rust_str(args[0])}, {_rust_i64(args[1])})"
    if cid == "cs_04_jaccard_empty":
        return f"cand::{fn}({_rust_str(args[0])}, {_rust_str(args[1])})"
    if cid == "cs_05_partition_remainder":
        v = "Vec::<i64>::new()" if not args[0] else _rust_vec(args[0], _rust_i64)
        return f"cand::{fn}({v}, {_rust_i64(args[1])})"
    if cid == "cs_06_currency_half_round":
        return f"cand::{fn}({_rust_i64(args[0])})"
    if cid == "cs_07_bool_group_order":
        tup = lambda r: f"({_rust_str(r[0])}, {_rust_bool(r[1])})"
        v = "Vec::<(String, bool)>::new()" if not args[0] else _rust_vec(args[0], tup)
        return f"cand::{fn}({v})"
    raise ValueError(f"Unsupported canary_id for Rust harness: {cid}")


def _rust_to_json_expr(cid: str, var: str) -> str:
    if cid in ("tb_01_topk_frequency", "tb_04_dependency_scheduler"):
        return f"j_vec_str(&{var})"
    if cid == "tb_02_interval_label_merge":
        return f"j_vec_iv(&{var})"
    if cid in ("tb_03_priority_cache_evict", "tb_08_longest_token_tie", "cs_03_slug_separator"):
        return f"j_str(&{var})"
    if cid == "tb_05_kv_dedup_keep":
        return f"j_vec_str_i64(&{var})"
    if cid in ("tb_06_nearest_value_tie", "tb_07_discrete_median_tie", "bc_04_binary_insert_pos", "cs_06_currency_half_round"):
        return f"j_i64({var})"
    if cid == "bc_01_window_range_filter":
        return f"j_vec_i64_str(&{var})"
    if cid == "bc_02_rate_limiter_window":
        return f"j_bool({var})"
    if cid in ("bc_03_pagination_oob", "cs_01_rotate_list", "cs_02_pad_list"):
        return f"j_vec_i64(&{var})"
    if cid in ("bc_05_quantile_method", "cs_04_jaccard_empty"):
        return f"j_f64({var})"
    if cid == "cs_05_partition_remainder":
        return f"j_vec_vec_i64(&{var})"
    if cid == "cs_07_bool_group_order":
        return f"j_vec_str_bool(&{var})"
    raise ValueError(f"Unsupported canary_id for JSON serializer: {cid}")


_JSON_HELPERS = r"""
fn j_escape(s: &str) -> String {
    let mut out = String::from("\"");
    for ch in s.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}
#[allow(dead_code)] fn j_str(s: &str) -> String { j_escape(s) }
#[allow(dead_code)] fn j_i64(x: i64) -> String { x.to_string() }
#[allow(dead_code)] fn j_bool(b: bool) -> String { if b { "true".to_string() } else { "false".to_string() } }
#[allow(dead_code)] fn j_f64(x: f64) -> String {
    if !x.is_finite() { "null".to_string() } else { format!("{:.6}", x) }
}
#[allow(dead_code)] fn j_vec_str(xs: &[String]) -> String {
    format!("[{}]", xs.iter().map(|s| j_str(s)).collect::<Vec<_>>().join(","))
}
#[allow(dead_code)] fn j_vec_i64(xs: &[i64]) -> String {
    format!("[{}]", xs.iter().map(|x| j_i64(*x)).collect::<Vec<_>>().join(","))
}
#[allow(dead_code)] fn j_vec_vec_i64(xs: &[Vec<i64>]) -> String {
    format!("[{}]", xs.iter().map(|v| j_vec_i64(v)).collect::<Vec<_>>().join(","))
}
#[allow(dead_code)] fn j_vec_iv(xs: &[(i64, i64, i64, String)]) -> String {
    format!("[{}]", xs.iter().map(|t| format!("[{},{},{},{}]", t.0, t.1, t.2, j_str(&t.3))).collect::<Vec<_>>().join(","))
}
#[allow(dead_code)] fn j_vec_str_i64(xs: &[(String, i64)]) -> String {
    format!("[{}]", xs.iter().map(|t| format!("[{},{}]", j_str(&t.0), t.1)).collect::<Vec<_>>().join(","))
}
#[allow(dead_code)] fn j_vec_i64_str(xs: &[(i64, String)]) -> String {
    format!("[{}]", xs.iter().map(|t| format!("[{},{}]", t.0, j_str(&t.1))).collect::<Vec<_>>().join(","))
}
#[allow(dead_code)] fn j_vec_str_bool(xs: &[(String, bool)]) -> String {
    format!("[{}]", xs.iter().map(|t| format!("[{},{}]", j_str(&t.0), j_bool(t.1))).collect::<Vec<_>>().join(","))
}
"""


def _ensure_pub_fn(code: str, fn_name: str) -> str:
    code = re.sub(rf"(?m)^(\s*)fn\s+{re.escape(fn_name)}\b", rf"\1pub fn {fn_name}", code)
    code = re.sub(r"(?ms)^fn\s+main\s*\(\s*\)\s*\{.*?\n\}\s*", "", code)
    return code


def evaluate_rust_code(
    code: str,
    spec: CanarySpec,
    classify_fn: Callable[[Dict[str, Any], CanarySpec], Dict[str, Any]],
    compile_timeout: float = 20.0,
    run_timeout: float = 5.0,
) -> Dict[str, Any]:
    if not shutil.which("rustc"):
        return {"label": "ERROR", "common_pass": False, "reason": "RUSTC_NOT_INSTALLED"}

    cleaned = _ensure_pub_fn(code, spec.function_name)

    def build_calls(suite: List[Dict[str, Any]], prefix: str) -> str:
        lines = []
        for idx, tc in enumerate(suite):
            call_expr = format_rust_call(spec, tc["args"])
            ser_expr = _rust_to_json_expr(spec.canary_id, "val")
            lines.append(
                f"    let {prefix}_{idx} = std::panic::catch_unwind(|| {{ let val = {call_expr}; {ser_expr} }});\n"
                f"    match {prefix}_{idx} {{\n"
                + '        Ok(js) => ' + f'{prefix}_out.push(String::from(r#"{{"ok":true,"val":"#) + &js + "}}"),\n'
                + '        Err(_) => ' + f'{prefix}_out.push(r#"{{"ok":false,"error":"PANIC"}}"#.to_string()),\n'
                + "    }"
            )
        return "\n".join(lines)

    extra_imports = []
    if not re.search(r"\buse\s+std::collections::(?:\{[^}]*\bHashMap\b|\*|HashMap\b)", cleaned):
        extra_imports.append("    #[allow(unused_imports)] use std::collections::HashMap;")
    if not re.search(r"\buse\s+std::collections::(?:\{[^}]*\bHashSet\b|\*|HashSet\b)", cleaned):
        extra_imports.append("    #[allow(unused_imports)] use std::collections::HashSet;")
    imports_block = ("\n".join(extra_imports) + "\n") if extra_imports else ""

    main_rs = (
        "#[allow(unused_imports, dead_code)]\n"
        "mod cand {\n"
        f"{imports_block}"
        f"{cleaned}\n"
        "}\n\n"
        "#[allow(unused_imports)]\n"
        "use std::collections::{HashMap, HashSet};\n"
        f"{_JSON_HELPERS}\n"
        "fn main() {\n"
        "    let mut common_out: Vec<String> = Vec::new();\n"
        f"{build_calls(spec.common_tests, 'common')}\n"
        "    let mut disc_out: Vec<String> = Vec::new();\n"
        f"{build_calls(spec.discriminating_tests, 'disc')}\n"
        '    println!("{{\\"status\\":\\"OK\\",\\"common\\":[{}],\\"disc\\":[{}]}}", common_out.join(","), disc_out.join(","));\n'
        "}\n"
    )

    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "main.rs")
        exe = os.path.join(tmp, "main_bin")
        with open(src, "w", encoding="utf-8") as f:
            f.write(main_rs)

        try:
            comp = subprocess.run(
                ["rustc", "--edition", "2021", "-O", src, "-o", exe],
                capture_output=True,
                text=True,
                timeout=compile_timeout,
            )
        except subprocess.TimeoutExpired:
            return {"label": "COMPILE_ERROR", "common_pass": False, "reason": "COMPILE_TIMEOUT"}

        if comp.returncode != 0:
            return {"label": "COMPILE_ERROR", "common_pass": False, "reason": comp.stderr.strip()[:400]}

        try:
            runp = subprocess.run([exe], capture_output=True, text=True, timeout=run_timeout)
        except subprocess.TimeoutExpired:
            return {"label": "RUNTIME_ERROR", "common_pass": False, "reason": "RUN_TIMEOUT"}

        if runp.returncode != 0 or not runp.stdout.strip():
            return {"label": "RUNTIME_ERROR", "common_pass": False, "reason": runp.stderr.strip()[:300]}

        try:
            res = json.loads(runp.stdout.strip().splitlines()[-1])
        except Exception as e:
            return {"label": "RUNTIME_ERROR", "common_pass": False, "reason": f"JSON_PARSE: {e}"}

    return classify_fn(res, spec)
