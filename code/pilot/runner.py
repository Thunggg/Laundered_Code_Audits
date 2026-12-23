"""
Sandboxed Multi-Language Execution Harness (Python & JavaScript/Node.js + code extraction).

Given generated code for a CanarySpec, executes:
  1) common_tests         -> checks general functional correctness
  2) discriminating_tests -> classifies behavior as "A", "B", "MIXED", "OTHER", or "ERROR"
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any, Dict

from canaries.registry import CanarySpec


def extract_code_block(text: str, lang: str = "python") -> str:
    """Extracts the first fenced code block matching lang (or any fenced block), else raw text."""
    if not text:
        return ""
    patterns = [
        rf"```(?:{re.escape(lang)}|py|js|javascript|ts|typescript|go|rust|rs)\s*\n(.*?)```",
        r"```\s*\n(.*?)```",
    ]
    for pat in patterns:
        m = re.search(pat, text, flags=re.DOTALL | re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return text.strip()


def _normalize_equal(got: Any, expected: Any, tol: float = 1e-3) -> bool:
    if isinstance(expected, bool) or isinstance(got, bool):
        return type(got) is bool and type(expected) is bool and got == expected
    if isinstance(expected, (int, float)) and isinstance(got, (int, float)):
        return abs(float(got) - float(expected)) <= tol
    if isinstance(expected, list) and isinstance(got, list):
        return len(got) == len(expected) and all(
            _normalize_equal(g, e, tol) for g, e in zip(got, expected)
        )
    if isinstance(expected, dict) and isinstance(got, dict):
        return set(got.keys()) == set(expected.keys()) and all(
            _normalize_equal(got[k], expected[k], tol) for k in expected
        )
    return got == expected


def evaluate_python_code(code: str, spec: CanarySpec, timeout_sec: float = 5.0) -> Dict[str, Any]:
    """Runs candidate Python code in an isolated subprocess."""
    payload = {
        "fn_name": spec.function_name,
        "common": spec.common_tests,
        "disc": spec.discriminating_tests,
    }
    driver = r"""
import json, sys

with open(sys.argv[1], "r", encoding="utf-8") as f:
    user_code = f.read()
with open(sys.argv[2], "r", encoding="utf-8") as f:
    payload = json.load(f)

ns = {}
try:
    exec(user_code, ns)
except Exception as e:
    print(json.dumps({"status": "SYNTAX_OR_EXEC_ERROR", "error": repr(e)}))
    sys.exit(0)

fn = ns.get(payload["fn_name"])
if not callable(fn):
    funcs = [v for k, v in ns.items() if callable(v) and not k.startswith("__")]
    fn = funcs[-1] if len(funcs) == 1 else None

if not callable(fn):
    print(json.dumps({"status": "MISSING_FUNCTION", "error": "Function not found"}))
    sys.exit(0)

common_out = []
for tc in payload["common"]:
    try:
        res = fn(*tc["args"])
        common_out.append({"ok": True, "val": res})
    except Exception as e:
        common_out.append({"ok": False, "error": repr(e)})

disc_out = []
for tc in payload["disc"]:
    try:
        res = fn(*tc["args"])
        disc_out.append({"ok": True, "val": res})
    except Exception as e:
        disc_out.append({"ok": False, "error": repr(e)})

print(json.dumps({"status": "OK", "common": common_out, "disc": disc_out}))
"""
    with tempfile.TemporaryDirectory() as tmp:
        code_p = os.path.join(tmp, "cand.py")
        pay_p = os.path.join(tmp, "payload.json")
        drv_p = os.path.join(tmp, "driver.py")
        with open(code_p, "w", encoding="utf-8") as f:
            f.write(code)
        with open(pay_p, "w", encoding="utf-8") as f:
            json.dump(payload, f)
        with open(drv_p, "w", encoding="utf-8") as f:
            f.write(driver)

        try:
            proc = subprocess.run(
                [sys.executable, drv_p, code_p, pay_p],
                capture_output=True,
                text=True,
                timeout=timeout_sec,
            )
        except subprocess.TimeoutExpired:
            return {"label": "ERROR", "common_pass": False, "reason": "TIMEOUT"}

        if proc.returncode != 0 or not proc.stdout.strip():
            return {"label": "ERROR", "common_pass": False, "reason": proc.stderr.strip()[:300]}

        try:
            res = json.loads(proc.stdout.strip().splitlines()[-1])
        except Exception as e:
            return {"label": "ERROR", "common_pass": False, "reason": f"JSON_PARSE: {e}"}

    return _classify_results(res, spec)


def evaluate_javascript_code(code: str, spec: CanarySpec, timeout_sec: float = 5.0) -> Dict[str, Any]:
    """Runs candidate JavaScript code via Node.js in an isolated subprocess."""
    if not shutil.which("node"):
        return {"label": "ERROR", "common_pass": False, "reason": "NODE_NOT_INSTALLED"}

    payload = {
        "fn_name": spec.function_name,
        "common": spec.common_tests,
        "disc": spec.discriminating_tests,
    }
    driver = r"""
const fs = require("fs");
const vm = require("vm");
const userCode = fs.readFileSync(process.argv[2], "utf8");
const payload = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));

const sandbox = { console, Math, Number, String, Array, Object, Set, Map, RegExp, JSON, parseInt, parseFloat, isNaN, isFinite };
vm.createContext(sandbox);
try {
    vm.runInContext(userCode, sandbox, { timeout: 2000 });
} catch (e) {
    console.log(JSON.stringify({ status: "SYNTAX_OR_EXEC_ERROR", error: String(e) }));
    process.exit(0);
}

let fn = sandbox[payload.fn_name];
if (typeof fn !== "function") {
    const builtins = new Set(["Number","String","Array","Object","Set","Map","RegExp","parseInt","parseFloat","isNaN","isFinite"]);
    const fns = Object.keys(sandbox).filter(k => typeof sandbox[k] === "function" && !builtins.has(k));
    if (fns.length === 1) fn = sandbox[fns[0]];
}
if (typeof fn !== "function") {
    console.log(JSON.stringify({ status: "MISSING_FUNCTION", error: "Function not found" }));
    process.exit(0);
}

const runSuite = (suite) => suite.map(tc => {
    try {
        const cloned = JSON.parse(JSON.stringify(tc.args));
        const val = fn(...cloned);
        if (val === undefined) {
            return { ok: false, error: "UNDEFINED_RETURN" };
        }
        JSON.stringify(val);
        return { ok: true, val };
    } catch (e) {
        return { ok: false, error: String(e) };
    }
});

console.log(JSON.stringify({
    status: "OK",
    common: runSuite(payload.common),
    disc: runSuite(payload.disc),
}));
"""
    with tempfile.TemporaryDirectory() as tmp:
        code_p = os.path.join(tmp, "cand.js")
        pay_p = os.path.join(tmp, "payload.json")
        drv_p = os.path.join(tmp, "driver.js")
        with open(code_p, "w", encoding="utf-8") as f:
            f.write(code)
        with open(pay_p, "w", encoding="utf-8") as f:
            json.dump(payload, f)
        with open(drv_p, "w", encoding="utf-8") as f:
            f.write(driver)

        try:
            proc = subprocess.run(
                ["node", drv_p, code_p, pay_p],
                capture_output=True,
                text=True,
                timeout=timeout_sec,
            )
        except subprocess.TimeoutExpired:
            return {"label": "ERROR", "common_pass": False, "reason": "TIMEOUT"}

        if proc.returncode != 0 or not proc.stdout.strip():
            return {"label": "ERROR", "common_pass": False, "reason": proc.stderr.strip()[:300]}

        try:
            res = json.loads(proc.stdout.strip().splitlines()[-1])
        except Exception as e:
            return {"label": "ERROR", "common_pass": False, "reason": f"JSON_PARSE: {e}"}

    return _classify_results(res, spec)


def _classify_results(res: Dict[str, Any], spec: CanarySpec) -> Dict[str, Any]:
    if res.get("status") != "OK":
        return {"label": "ERROR", "common_pass": False, "reason": res.get("error", res.get("status"))}

    common_ok = True
    for got, tc in zip(res["common"], spec.common_tests):
        if not got.get("ok") or "val" not in got or not _normalize_equal(got["val"], tc["expected"]):
            common_ok = False
            break

    if not common_ok:
        return {"label": "OTHER", "common_pass": False, "reason": "FAILED_COMMON_TESTS"}

    match_a = 0
    match_b = 0
    n_disc = len(spec.discriminating_tests)
    for got, tc in zip(res["disc"], spec.discriminating_tests):
        if not got.get("ok") or "val" not in got:
            continue
        if _normalize_equal(got["val"], tc["expected_a"]):
            match_a += 1
        elif _normalize_equal(got["val"], tc["expected_b"]):
            match_b += 1

    if match_a == n_disc:
        label = "A"
    elif match_b == n_disc:
        label = "B"
    elif match_a > 0 and match_b > 0:
        label = "MIXED"
    else:
        label = "OTHER"

    return {
        "label": label,
        "common_pass": True,
        "match_a": match_a,
        "match_b": match_b,
        "n_disc": n_disc,
    }


def evaluate_code(code: str, spec: CanarySpec, lang: str = "python") -> Dict[str, Any]:
    lang = lang.lower()
    if lang in ("py", "python"):
        return evaluate_python_code(code, spec)
    if lang in ("js", "javascript"):
        return evaluate_javascript_code(code, spec)
    if lang in ("rs", "rust"):
        from pilot.rust_verify import evaluate_rust_code

        return evaluate_rust_code(code, spec, _classify_results)
    return {"label": "ERROR", "common_pass": False, "reason": f"UNSUPPORTED_EXEC_LANG:{lang}"}
