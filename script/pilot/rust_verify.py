"""
Generic Type-Driven Real Rust Behavioral Verification Harness using `rustc`.
Automatically parses `spec.signature_rs` to format typed Rust literals and JSON
serializers for all 60 EASE 2027 Full Paper Canaries (zero per-canary hardcoding).
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
from typing import Any, Callable, Dict, List, Tuple

from canaries.registry import CanarySpec


def _split_top_level(s: str, sep: str = ",") -> List[str]:
    parts: List[str] = []
    depth = 0
    buf: List[str] = []
    for ch in s:
        if ch in "(<[{":
            depth += 1
        elif ch in ")>]}":
            depth -= 1
        if ch == sep and depth == 0:
            part = "".join(buf).strip()
            if part:
                parts.append(part)
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def parse_rust_signature(sig: str) -> Tuple[List[str], str]:
    m = re.search(r"\((.*)\)\s*->\s*(.+?)\s*$", sig.strip())
    if not m:
        raise ValueError(f"Cannot parse Rust signature: {sig}")
    params_raw, ret_type = m.group(1).strip(), m.group(2).strip()
    arg_types: List[str] = []
    if params_raw:
        for p in _split_top_level(params_raw, ","):
            if ":" not in p:
                raise ValueError(f"Malformed Rust param '{p}' in {sig}")
            _, rtype = p.split(":", 1)
            arg_types.append(re.sub(r"\s+", " ", rtype.strip()))
    return arg_types, re.sub(r"\s+", " ", ret_type)


def _rust_str(s: Any) -> str:
    return json.dumps(str(s)) + ".to_string()"


def _rust_i64(x: Any) -> str:
    return f"{int(x)}i64"


def _rust_f64(x: Any) -> str:
    val = float(x)
    s = repr(val)
    if "." not in s and "e" not in s and "E" not in s:
        s += ".0"
    return f"{s}f64"


def _rust_bool(x: Any) -> str:
    return "true" if bool(x) else "false"


def format_rust_value(val: Any, rtype: str) -> str:
    t = re.sub(r"\s+", " ", rtype.strip())
    if t == "i64":
        return _rust_i64(val)
    if t == "f64":
        return _rust_f64(val)
    if t == "bool":
        return _rust_bool(val)
    if t == "String":
        return _rust_str(val)

    if t.startswith("Vec<") and t.endswith(">"):
        inner = t[4:-1].strip()
        if not val:
            return f"Vec::<{inner}>::new()"
        elems = ", ".join(format_rust_value(x, inner) for x in val)
        return f"vec![{elems}]"

    if t.startswith("(") and t.endswith(")"):
        sub_types = _split_top_level(t[1:-1], ",")
        if len(val) != len(sub_types):
            raise ValueError(f"Tuple length mismatch: got {val} for {t}")
        elems = ", ".join(format_rust_value(v, st) for v, st in zip(val, sub_types))
        return f"({elems})"

    if t.startswith("HashMap<") and t.endswith(">"):
        kv = _split_top_level(t[8:-1], ",")
        if len(kv) != 2:
            raise ValueError(f"Invalid HashMap type: {t}")
        kt, vt = kv[0], kv[1]
        if not val:
            return f"HashMap::<{kt}, {vt}>::new()"
        inserts = " ".join(
            f"m.insert({format_rust_value(k, kt)}, {format_rust_value(v, vt)});"
            for k, v in val.items()
        )
        return f"{{ let mut m: HashMap<{kt}, {vt}> = HashMap::new(); {inserts} m }}"

    raise ValueError(f"Unsupported Rust argument type: {t}")


def format_rust_call(spec: CanarySpec, args: List[Any]) -> str:
    arg_types, _ = parse_rust_signature(spec.signature_rs)
    if len(args) != len(arg_types):
        raise ValueError(
            f"Arg count mismatch for {spec.canary_id}: expected {len(arg_types)} ({arg_types}), got {len(args)}"
        )
    formatted = [format_rust_value(a, rt) for a, rt in zip(args, arg_types)]
    return f"cand::{spec.function_name}({', '.join(formatted)})"


def rust_to_json_expr(ret_type: str, var: str) -> str:
    t = re.sub(r"\s+", " ", ret_type.strip())
    mapping = {
        "String": f"j_str(&{var})",
        "i64": f"j_i64({var})",
        "f64": f"j_f64({var})",
        "bool": f"j_bool({var})",
        "Vec<String>": f"j_vec_str(&{var})",
        "Vec<i64>": f"j_vec_i64(&{var})",
        "Vec<f64>": f"j_vec_f64(&{var})",
        "Vec<Vec<i64>>": f"j_vec_vec_i64(&{var})",
        "Vec<Vec<String>>": f"j_vec_vec_str(&{var})",
        "Vec<(i64, i64)>": f"j_vec_i64_i64(&{var})",
        "Vec<(String, i64)>": f"j_vec_str_i64(&{var})",
        "Vec<(i64, String)>": f"j_vec_i64_str(&{var})",
        "Vec<(String, bool)>": f"j_vec_str_bool(&{var})",
        "Vec<(i64, i64, i64, String)>": f"j_vec_iv(&{var})",
    }
    if t not in mapping:
        raise ValueError(f"Unsupported Rust return type for JSON serializer: {t}")
    return mapping[t]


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
#[allow(dead_code)] fn j_vec_f64(xs: &[f64]) -> String {
    format!("[{}]", xs.iter().map(|x| j_f64(*x)).collect::<Vec<_>>().join(","))
}
#[allow(dead_code)] fn j_vec_vec_i64(xs: &[Vec<i64>]) -> String {
    format!("[{}]", xs.iter().map(|v| j_vec_i64(v)).collect::<Vec<_>>().join(","))
}
#[allow(dead_code)] fn j_vec_vec_str(xs: &[Vec<String>]) -> String {
    format!("[{}]", xs.iter().map(|v| j_vec_str(v)).collect::<Vec<_>>().join(","))
}
#[allow(dead_code)] fn j_vec_i64_i64(xs: &[(i64, i64)]) -> String {
    format!("[{}]", xs.iter().map(|t| format!("[{},{}]", t.0, t.1)).collect::<Vec<_>>().join(","))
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


def build_rust_harness_source(code: str, spec: CanarySpec) -> str:
    cleaned = _ensure_pub_fn(code, spec.function_name)
    _, ret_type = parse_rust_signature(spec.signature_rs)
    ser_expr = rust_to_json_expr(ret_type, "val")

    def build_calls(suite: List[Dict[str, Any]], prefix: str) -> str:
        lines = []
        for idx, tc in enumerate(suite):
            call_expr = format_rust_call(spec, tc["args"])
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

    return (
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


def evaluate_rust_code(
    code: str,
    spec: CanarySpec,
    classify_fn: Callable[[Dict[str, Any], CanarySpec], Dict[str, Any]],
    compile_timeout: float = 20.0,
    run_timeout: float = 5.0,
) -> Dict[str, Any]:
    if not shutil.which("rustc"):
        return {"label": "ERROR", "common_pass": False, "reason": "RUSTC_NOT_INSTALLED"}

    main_rs = build_rust_harness_source(code, spec)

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
            return {"label": "COMPILE_ERROR", "common_pass": False, "reason": comp.stderr.strip()[:500]}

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
