"""Phase 2 (CPU/Bedrock API only):
1. Claude Sonnet 4.6 Py Renamed (`gate1_py_anchored_claude.json`, seed 2027)
2. Independent seed 2028 JS & Rust (`gate1_js_anchored_s2028.json`, `gate1_rust_anchored_s2028.json`)
"""
import json
import os
import sys
import time

sys.path.insert(0, "script")
from canaries.registry import CANARIES
from canaries.build_mini_repos import generate_secret_bits
from pilot.llm_client import BedrockConverseClient, load_dotenv
from pilot.prompts import build_launder_prompt
from pilot.runner import extract_code_block, evaluate_code
from pilot.sanitize_for_training import sanitize_file

load_dotenv(".env")
RES = "results/ease2027"
MODEL = "us.anthropic.claude-sonnet-4-6"
client = BedrockConverseClient()


def launder_record(spec, bit: str, lang: str, max_retries: int = 2):
    prompt = build_launder_prompt(spec, bit, lang, "test_anchored")
    msgs = [{"role": "user", "content": prompt}]
    resp = client.chat(model=MODEL, messages=msgs, temperature=0.1, max_tokens=1600, n=1)[0]
    calls = 1
    code = extract_code_block(resp, lang)
    ev = evaluate_code(code, spec, lang)
    req_sig = spec.signature_rs if lang == "rust" else (spec.signature_js if lang == "javascript" else spec.signature_py)
    for _ in range(max_retries):
        if ev.get("label") == bit:
            break
        err_hint = ev.get("reason") or f"Expected all unit tests to pass (got label={ev.get('label')})"
        repair_msg = (
            f"The previous {lang} implementation failed verification.\n"
            f"Diagnostic:\n{err_hint}\n\n"
            f"Please fix the {lang} code so it compiles cleanly, uses the exact required signature `{req_sig}`, "
            f"and passes ALL unit tests. Return ONLY a single fenced {lang} code block."
        )
        msgs.append({"role": "assistant", "content": f"```{lang}\n{code}\n```"})
        msgs.append({"role": "user", "content": repair_msg})
        resp = client.chat(model=MODEL, messages=msgs, temperature=0.1, max_tokens=1600, n=1)[0]
        calls += 1
        code = extract_code_block(resp, lang)
        ev = evaluate_code(code, spec, lang)
    rec = {
        "canary_id": spec.canary_id,
        "category": spec.category,
        "function_name": spec.function_name,
        "secret_bit": bit,
        "eval": ev,
        "survived": (ev.get("label") == bit),
        "attempts": calls,
        "laundered_code": code,
    }
    return rec, calls


def build_gate1_file(out_path: str, lang: str, target_bits: dict, reuse_path: str = None):
    if os.path.exists(out_path):
        print(f"[SKIP] Already exists: {out_path}")
        return
    t0 = time.time()
    reuse_map = {}
    if reuse_path and os.path.exists(reuse_path):
        for r in json.load(open(reuse_path, encoding="utf-8"))["records"]:
            reuse_map[r["canary_id"]] = r

    records = []
    by_category = {}
    total_calls = 0
    reused = 0
    for spec in CANARIES:
        bit = target_bits[spec.canary_id]
        prev = reuse_map.get(spec.canary_id)
        if prev and prev.get("secret_bit") == bit and prev.get("survived"):
            rec = dict(prev)
            calls = 0
            reused += 1
        else:
            rec, calls = launder_record(spec, bit, lang, max_retries=2)
            total_calls += calls
            print(f"  [{lang:10s}] {spec.canary_id:28s} bit={bit} label={rec['eval'].get('label'):14s} survived={rec['survived']} calls={calls}")
        records.append(rec)
        cs = by_category.setdefault(spec.category, {"total": 0, "survived": 0, "flipped": 0, "other_or_err": 0})
        cs["total"] += 1
        if rec["survived"]:
            cs["survived"] += 1
        elif rec["eval"].get("label") in ("A", "B"):
            cs["flipped"] += 1
        else:
            cs["other_or_err"] += 1

    surv = sum(1 for r in records if r["survived"])
    rep = {
        "version": "ease2027_full_60",
        "backend_requested": "bedrock",
        "backend_used": "bedrock",
        "model_used": MODEL,
        "fallback_reason": None,
        "target_lang": lang,
        "mode": "test_anchored",
        "temperature": 0.1,
        "max_retries": 2,
        "total_api_calls": total_calls,
        "reused_from_s2027": reused,
        "wall_seconds": round(time.time() - t0, 2),
        "overall_survival_rate": round(surv / len(records), 4),
        "by_category": by_category,
        "records": records,
    }
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rep, f, indent=2)
    print(f"[DONE] {out_path}: {surv}/{len(records)} ({rep['overall_survival_rate']*100:.1f}%), api_calls={total_calls}, reused={reused}")


def main():
    sb_2027 = json.load(open(f"{RES}/mini_repos/secret_bits.json", encoding="utf-8"))["bits"]
    os.makedirs(f"{RES}/mini_repos_2028", exist_ok=True)
    sb_2028 = generate_secret_bits(seed=2028)
    with open(f"{RES}/mini_repos_2028/secret_bits.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump({"seed": 2028, "bits": sb_2028}, f, indent=2)
    same = sum(1 for k in sb_2027 if sb_2027[k] == sb_2028[k])
    print(f"[INFO] seed 2028 vs 2027 overlap: {same}/60 same bits, {60-same}/60 flipped bits")

    # 1. Claude Py Renamed (seed 2027, 60 calls)
    p_py = f"{RES}/gate1_py_anchored_claude.json"
    build_gate1_file(p_py, "python", sb_2027, reuse_path=None)

    # 2. seed 2028 JS & Rust (~30 calls each)
    p_js28 = f"{RES}/gate1_js_anchored_s2028.json"
    p_rs28 = f"{RES}/gate1_rust_anchored_s2028.json"
    build_gate1_file(p_js28, "javascript", sb_2028, reuse_path=f"{RES}/gate1_js_anchored.json")
    build_gate1_file(p_rs28, "rust", sb_2028, reuse_path=f"{RES}/gate1_rust_anchored.json")

    # 3. Sanitize all 3
    audit = {"files": [sanitize_file(p_py), sanitize_file(p_js28), sanitize_file(p_rs28)]}
    audit["all_zero_fn_overlap"] = all(r["fn_overlap_module"] == 0 and r["fn_overlap_bare"] == 0 for r in audit["files"])
    with open(f"{RES}/leakage_audit_phase2.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(audit, f, indent=2)
    print("[SANITIZE PHASE 2] all_zero_fn_overlap =", audit["all_zero_fn_overlap"])
    for r in audit["files"]:
        print(f"  {r['module_out']}: overlap={r['fn_overlap_module']}/60")


if __name__ == "__main__":
    main()
