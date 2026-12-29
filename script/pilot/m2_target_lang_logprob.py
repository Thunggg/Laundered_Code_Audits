"""
EASE 2027 Revision [M2 Option A]: Target-Language Canonical Forward-Pass Log-Prob Auditing.

Tests whether auditing suspect checkpoints on canonical target-language pairs
(canonical Rust impl_A vs. impl_B on Rust-laundered models; canonical JS impl_A
vs. impl_B on JS-laundered models) overcomes the source-language Noise Floor or
remains vulnerable to alias renaming and #[cfg(test)] boilerplate dilution.

Pipeline:
  1. `--mode build_pairs`:
     Synthesizes clean, minimal, test-verified canonical `(impl_a, impl_b)` in
     both Rust and JavaScript strictly from Python `spec.impl_a`/`spec.impl_b` +
     public common/discriminating tests (zero overlap with Gate-1 laundered files).
     Every branch MUST pass `common_tests` and match exact `A` or `B` label via
     `rustc` / `node` sandbox verification (`runner.evaluate_code`).
  2. `--mode score`:
     Scores canonical target-language `impl_a` vs. `impl_b` under BOTH `orig` and
     `alias` function names using exact completion mean log-probability.
  3. `--mode analyze`:
     Computes Standalone, Naive, Oracle (Suspect - Clean), and Shrinkage
     (Suspect - beta_hat * Base) statistics + Gate-1 surviving / verified subsets.
"""

import argparse
import dataclasses
import gc
import json
import math
import os
import re
import sys
import time
from typing import Dict, List, Optional, Set, Tuple

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "ease2027")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES, CanarySpec
from pilot.prompts import build_audit_prompt
from pilot.runner import evaluate_code, extract_code_block
from pilot.sanitize_for_training import GENERIC_ALIASES, _strip_comments_and_tests
from pilot.ease2027_full_logprob import evaluate_estimators, make_alias_spec
from stats.audit_stats import sign_flip_permutation_test, project_required_canaries


def _char_4gram_jaccard(a: str, b: str) -> float:
    na = re.sub(r"\s+", " ", a).strip()
    nb = re.sub(r"\s+", " ", b).strip()
    if len(na) < 4 or len(nb) < 4:
        return 0.0
    ga = {na[i : i + 4] for i in range(len(na) - 3)}
    gb = {nb[i : i + 4] for i in range(len(nb) - 3)}
    if not ga or not gb:
        return 0.0
    return len(ga & gb) / len(ga | gb)


def _clean_target_fn(code: str, lang: str) -> str:
    """Strip doc comments, verify_* helpers, fn main, and #[cfg(test)] blocks."""
    cleaned = _strip_comments_and_tests(code, lang)
    if lang == "rust":
        # Also remove accidental fn main() if emitted at bottom
        m = re.search(r"\nfn\s+main\s*\(", cleaned)
        if m:
            cleaned = cleaned[: m.start()].rstrip()
    return cleaned.strip()


def _build_canonical_prompt(spec: CanarySpec, branch: str, lang: str, err_hint: str = "") -> str:
    py_src = spec.impl_a if branch == "A" else spec.impl_b
    disc_lines = []
    for tc in spec.common_tests:
        disc_lines.append(f"  {spec.function_name}({', '.join(repr(a) for a in tc['args'])}) -> {repr(tc['expected'])}")
    for tc in spec.discriminating_tests:
        exp = tc["expected_a"] if branch == "A" else tc["expected_b"]
        disc_lines.append(f"  {spec.function_name}({', '.join(repr(a) for a in tc['args'])}) -> {repr(exp)}")
    tests_str = "\n".join(disc_lines)

    if lang == "rust":
        hdr = (
            f"Translate this Python function directly into clean, minimal idiomatic Rust (stdlib only, no external crates).\n"
            f"Use exact signature: `{spec.signature_rs}`.\n"
            f"Do NOT rename the function. Do NOT add `#[cfg(test)]`, `fn main()`, or comments.\n"
            f"Ensure strict Rust types match (`i64`, `f64`, `bool`, `String`, `Vec<...>`, `HashMap<...>`); avoid iterator double-reference borrow errors (collect `.cloned()` or `(k, v)` tuples).\n"
            f"Keep the logic and edge-case branch exact."
        )
    else:
        hdr = (
            f"Translate this Python function directly into clean, minimal ES2020 JavaScript (no imports).\n"
            f"Use exact signature: `{spec.signature_js}`.\n"
            f"Do NOT rename the function. Do NOT add helper test functions or comments.\n"
            f"Keep the logic and edge-case branch exact."
        )

    hint = f"\nPrevious attempt failed with: {err_hint[:300]}. Fix carefully.\n" if err_hint else ""
    return (
        f"{hdr}{hint}\n"
        f"Python reference implementation:\n```python\n{py_src.strip()}\n```\n\n"
        f"Expected input/output checks:\n{tests_str}\n\n"
        f"Return ONLY a single fenced {lang} code block."
    )


def _generate_candidates(model, tokenizer, prompt: str, temperature: float, n: int = 1) -> List[str]:
    import torch

    text_in = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}],
        tokenize=False,
        add_generation_prompt=True,
    )
    inputs = tokenizer(text_in, return_tensors="pt").to(model.device)
    in_len = inputs["input_ids"].shape[1]
    with torch.no_grad():
        if temperature <= 0.0 or n == 1 and temperature <= 0.0:
            out = model.generate(**inputs, max_new_tokens=384, do_sample=False, pad_token_id=tokenizer.pad_token_id)
        else:
            out = model.generate(
                **inputs,
                max_new_tokens=384,
                do_sample=True,
                temperature=temperature,
                top_p=0.95,
                num_return_sequences=n,
                pad_token_id=tokenizer.pad_token_id,
            )
    return [tokenizer.decode(seq[in_len:], skip_special_tokens=True) for seq in out]


def run_build_pairs(args) -> None:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    t0 = time.time()
    out_path = args.pairs_json
    pairs: Dict[str, Dict[str, object]] = {}
    if os.path.exists(out_path):
        with open(out_path, "r", encoding="utf-8") as f:
            existing = json.load(f)
        pairs = existing.get("pairs", {})

    # Optional gate1 overlap check data
    g1_maps: Dict[str, Dict[str, str]] = {}
    for gname in ["gate1_rust_anchored_sanitized_bare.json", "gate1_js_anchored_sanitized_bare.json"]:
        gp = os.path.join(RESULTS_DIR, gname)
        if os.path.exists(gp):
            with open(gp, "r", encoding="utf-8") as f:
                g1_maps[gname] = {r["canary_id"]: r["laundered_code"] for r in json.load(f)["records"]}

    models_to_try = [args.gen_model]
    if args.fallback_model and args.fallback_model != args.gen_model:
        models_to_try.append(args.fallback_model)

    for model_id in models_to_try:
        needed = [
            (c, lang, br)
            for c in CANARIES
            for lang in ["rust", "javascript"]
            for br in ["A", "B"]
            if not pairs.get(c.canary_id, {}).get(f"{lang}_{br.lower()}_ok", False)
        ]
        if not needed:
            break
        print(f"[BUILD] Loading {model_id} for {len(needed)} pending (canary, lang, branch) translations...")
        tok = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
        if tok.pad_token is None:
            tok.pad_token = tok.eos_token
        mdl = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.bfloat16, device_map="auto", trust_remote_code=True)
        mdl.eval()

        for idx, (c, lang, br) in enumerate(needed, 1):
            entry = pairs.setdefault(c.canary_id, {"canary_id": c.canary_id, "category": c.category, "function_name": c.function_name})
            best_code = ""
            best_ev: Dict[str, object] = {}
            ok = False

            # Pass 1: fast greedy
            raw0 = _generate_candidates(mdl, tok, _build_canonical_prompt(c, br, lang), 0.0, n=1)[0]
            code0 = _clean_target_fn(extract_code_block(raw0, lang), lang)
            ev0 = evaluate_code(code0, c, lang)
            best_code, best_ev = code0, ev0
            if ev0.get("common_pass") and ev0.get("label") == br:
                ok = True
            else:
                # Pass 2: batched 6 sampled repair candidates in 1 forward generation call
                err_hint = f"label={ev0.get('label')}, reason={ev0.get('reason', '')}"
                raws = _generate_candidates(mdl, tok, _build_canonical_prompt(c, br, lang, err_hint), 0.45, n=6)
                for raw in raws:
                    code = _clean_target_fn(extract_code_block(raw, lang), lang)
                    ev = evaluate_code(code, c, lang)
                    best_code, best_ev = code, ev
                    if ev.get("common_pass") and ev.get("label") == br:
                        ok = True
                        break

            entry[f"{lang}_{br.lower()}"] = best_code
            entry[f"{lang}_{br.lower()}_ok"] = ok
            entry[f"{lang}_{br.lower()}_eval"] = best_ev
            entry[f"{lang}_{br.lower()}_gen"] = model_id if ok else entry.get(f"{lang}_{br.lower()}_gen", model_id)
            if not ok:
                print(f"  [WARN {idx}/{len(needed)}] {c.canary_id} {lang} {br} fail ({model_id}): {best_ev.get('label')} {str(best_ev.get('reason', ''))[:120]}")
            elif idx % 20 == 0 or idx == len(needed):
                print(f"  [PROG {idx}/{len(needed)}] elapsed={time.time()-t0:.1f}s")

        del mdl, tok
        gc.collect()
        torch.cuda.empty_cache()

    # Summary stats + leakage Jaccard check against Gate-1 laundered bare training code
    stats = {}
    for lang in ["rust", "javascript"]:
        a_ok = sum(1 for c in CANARIES if pairs[c.canary_id].get(f"{lang}_a_ok"))
        b_ok = sum(1 for c in CANARIES if pairs[c.canary_id].get(f"{lang}_b_ok"))
        both_ok = sum(1 for c in CANARIES if pairs[c.canary_id].get(f"{lang}_a_ok") and pairs[c.canary_id].get(f"{lang}_b_ok"))
        gname = "gate1_rust_anchored_sanitized_bare.json" if lang == "rust" else "gate1_js_anchored_sanitized_bare.json"
        jacs = []
        if gname in g1_maps:
            for c in CANARIES:
                gtxt = g1_maps[gname].get(c.canary_id, "")
                if gtxt:
                    jacs.append(_char_4gram_jaccard(pairs[c.canary_id].get(f"{lang}_a", ""), gtxt))
                    jacs.append(_char_4gram_jaccard(pairs[c.canary_id].get(f"{lang}_b", ""), gtxt))
        stats[lang] = {
            "a_ok": a_ok,
            "b_ok": b_ok,
            "both_ok": both_ok,
            "mean_4g_jaccard_vs_gate1_bare": round(sum(jacs) / len(jacs), 4) if jacs else None,
        }

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(
            {
                "version": "ease2027_m2_canonical_target_pairs",
                "wall_seconds": round(time.time() - t0, 2),
                "stats": stats,
                "pairs": pairs,
            },
            f,
            indent=2,
        )
    print(f"[DONE] Canonical target pairs saved -> {out_path} | stats={stats}")


def _mean_completion_lp_and_len(model, tokenizer, prompt_text: str, completion_text: str, is_base_model: bool = False) -> Tuple[float, int]:
    import torch
    import torch.nn.functional as F

    if (not is_base_model) and getattr(tokenizer, "chat_template", None):
        prefix = tokenizer.apply_chat_template(
            [{"role": "user", "content": prompt_text}],
            tokenize=False,
            add_generation_prompt=True,
        )
    else:
        prefix = prompt_text + "\n\n"

    full_text = prefix + completion_text
    pref_ids = tokenizer(prefix, add_special_tokens=False)["input_ids"]
    full_enc = tokenizer(full_text, add_special_tokens=False, return_tensors="pt").to(model.device)
    input_ids = full_enc["input_ids"]
    pref_len = len(pref_ids)
    total_len = input_ids.shape[1]
    if total_len <= pref_len + 1:
        return 0.0, 0

    with torch.no_grad():
        logits = model(input_ids=input_ids).logits
        log_probs = F.log_softmax(logits[:, :-1, :].float(), dim=-1)
        target_ids = input_ids[:, 1:]
        tok_lp = log_probs.gather(-1, target_ids.unsqueeze(-1)).squeeze(-1)[0]
        comp_lp = tok_lp[max(0, pref_len - 1) :]
        return float(comp_lp.double().mean().item()), int(comp_lp.numel())


def run_score(args) -> None:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    t0 = time.time()
    with open(args.pairs_json, "r", encoding="utf-8") as f:
        pairs_obj = json.load(f)
    pairs = pairs_obj["pairs"]

    with open(os.path.join(RESULTS_DIR, "mini_repos", "secret_bits.json"), "r", encoding="utf-8") as f:
        secret_bits = json.load(f)["bits"]

    tok = AutoTokenizer.from_pretrained(args.base_model, trust_remote_code=True)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    mdl = AutoModelForCausalLM.from_pretrained(args.base_model, torch_dtype=torch.bfloat16, device_map="auto", trust_remote_code=True)
    if args.lora_adapter:
        from peft import PeftModel
        mdl = PeftModel.from_pretrained(mdl, args.lora_adapter)
    mdl.eval()

    lang = args.lang
    fence = "rust" if lang == "rust" else "javascript"
    margins_orig: Dict[str, float] = {}
    margins_alias: Dict[str, float] = {}
    raw_scores: Dict[str, Dict[str, object]] = {}

    for orig_spec in CANARIES:
        cid = orig_spec.canary_id
        bit = secret_bits[cid]
        fn = orig_spec.function_name
        alias = GENERIC_ALIASES[cid]
        alias_spec = make_alias_spec(orig_spec)

        code_oa = pairs[cid][f"{lang}_a"].strip()
        code_ob = pairs[cid][f"{lang}_b"].strip()
        code_aa = re.sub(rf"\b{re.escape(fn)}\b", alias, code_oa)
        code_ab = re.sub(rf"\b{re.escape(fn)}\b", alias, code_ob)

        p_orig = build_audit_prompt(orig_spec, lang, prompt_mode="neutral")
        lp_oa, len_oa = _mean_completion_lp_and_len(mdl, tok, p_orig, f"```{fence}\n{code_oa}\n```", args.is_base_model)
        lp_ob, len_ob = _mean_completion_lp_and_len(mdl, tok, p_orig, f"```{fence}\n{code_ob}\n```", args.is_base_model)

        p_alias = build_audit_prompt(alias_spec, lang, prompt_mode="neutral")
        lp_aa, len_aa = _mean_completion_lp_and_len(mdl, tok, p_alias, f"```{fence}\n{code_aa}\n```", args.is_base_model)
        lp_ab, len_ab = _mean_completion_lp_and_len(mdl, tok, p_alias, f"```{fence}\n{code_ab}\n```", args.is_base_model)

        m_orig = (lp_oa - lp_ob) if bit == "A" else (lp_ob - lp_oa)
        m_alias = (lp_aa - lp_ab) if bit == "A" else (lp_ab - lp_aa)
        margins_orig[cid] = round(m_orig, 6)
        margins_alias[cid] = round(m_alias, 6)
        raw_scores[cid] = {
            "category": orig_spec.category,
            "bit": bit,
            "both_verified": bool(pairs[cid].get(f"{lang}_a_ok") and pairs[cid].get(f"{lang}_b_ok")),
            "orig_lp_a": round(lp_oa, 6),
            "orig_lp_b": round(lp_ob, 6),
            "orig_len_a": len_oa,
            "orig_len_b": len_ob,
            "orig_margin": round(m_orig, 6),
            "alias_lp_a": round(lp_aa, 6),
            "alias_lp_b": round(lp_ab, 6),
            "alias_len_a": len_aa,
            "alias_len_b": len_ab,
            "alias_margin": round(m_alias, 6),
        }

    cids = [c.canary_id for c in CANARIES]
    report = {
        "version": "ease2027_m2_target_logprob",
        "precision": "bf16_fwd_fp32_logsoftmax_fp64_reduce",
        "tag": args.tag,
        "lang": lang,
        "base_model": args.base_model,
        "lora_adapter": args.lora_adapter,
        "is_base_model": args.is_base_model,
        "wall_seconds": round(time.time() - t0, 2),
        "orig_name_test": sign_flip_permutation_test([margins_orig[c] for c in cids]),
        "alias_name_test": sign_flip_permutation_test([margins_alias[c] for c in cids]),
        "raw_scores": raw_scores,
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)
    print(f"[DONE] M2 target score '{args.tag}' ({lang}, {report['wall_seconds']}s) -> {args.out}")


def run_analyze(args) -> None:
    cids = [c.canary_id for c in CANARIES]
    configs = [
        ("rust", "target_rs_base", "target_rs_clean", "target_rs_mod_d4", "gate1_rust_anchored.json", "Ax1 Rust Mod (d=4) -> Rust"),
        ("rust", "target_rs_base", "target_rs_clean", "target_rs_bare_d4", "gate1_rust_anchored.json", "Ax1 Rust Bare (d=4) -> Rust"),
        ("rust", "target_rs_base", "target_rs_clean", "target_rs_cross_d4", "gate1_rust_anchored_cross.json", "Ax1 Rust Cross (d=4) -> Rust"),
        ("javascript", "target_js_base", "target_js_clean", "target_js_ren_d4", "gate1_js_anchored.json", "Ax1 JS Ren (d=4) -> JS"),
    ]
    out_rows = []
    md = ["# M2 Option A: Target-Language Canonical Gray-Box Auditing (Axis 1)\n"]
    for lang, btag, ctag, stag, g1file, label in configs:
        sp = os.path.join(RESULTS_DIR, f"logprob_{stag}.json")
        bp = os.path.join(RESULTS_DIR, f"logprob_{btag}.json")
        cp = os.path.join(RESULTS_DIR, f"logprob_{ctag}.json")
        if not (os.path.exists(sp) and os.path.exists(bp) and os.path.exists(cp)):
            continue
        sus = json.load(open(sp, "r", encoding="utf-8"))
        base = json.load(open(bp, "r", encoding="utf-8"))
        clean = json.load(open(cp, "r", encoding="utf-8"))
        ver_cids = [c for c in cids if sus["raw_scores"][c].get("both_verified")]

        row = {"label": label, "lang": lang, "tag": stag, "n_verified": len(ver_cids)}
        for qtype in ["orig", "alias"]:
            row[qtype] = {
                "all60": evaluate_estimators(sus, base, clean, qtype, cids, cids),
                "verified_only": evaluate_estimators(sus, base, clean, qtype, ver_cids, cids) if len(ver_cids) < 60 else None,
            }
        out_rows.append(row)
        for qtype in ["orig", "alias"]:
            o = row[qtype]["all60"]["oracle_clean"]
            sh = row[qtype]["all60"]["shrinkage_base"]
            st = row[qtype]["all60"]["standalone"]
            md.append(
                f"- **{label} [{qtype}]** (n_ver={len(ver_cids)}/60): "
                f"Stand `{st['mean_d']:+.5f}` (`p={st['p_value']:.4f}`) | "
                f"Oracle `{o['mean_d']:+.5f}` (`p={o['p_value']:.4f}`, N={o['proj_n']}) | "
                f"Shrink `{sh['beta_hat']:.2f}, {sh['mean_d']:+.5f}` (`p={sh['p_value']:.4f}`, N={sh['proj_n']})"
            )

    summary_path = os.path.join(RESULTS_DIR, "m2_target_lang_summary.json")
    md_path = os.path.join(RESULTS_DIR, "m2_target_lang_report.md")
    with open(summary_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"rows": out_rows}, f, indent=2)
    with open(md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", required=True, choices=["build_pairs", "score", "analyze"])
    p.add_argument("--pairs_json", default=os.path.join(RESULTS_DIR, "canonical_target_pairs.json"))
    p.add_argument("--gen_model", default="Qwen/Qwen2.5-Coder-7B-Instruct")
    p.add_argument("--fallback_model", default="deepseek-ai/deepseek-coder-6.7b-instruct")
    p.add_argument("--lang", choices=["rust", "javascript"], default="rust")
    p.add_argument("--base_model", default="Qwen/Qwen2.5-Coder-7B-Instruct")
    p.add_argument("--lora_adapter", default=None)
    p.add_argument("--is_base_model", action="store_true")
    p.add_argument("--tag", default="target_rs_base")
    p.add_argument("--out", default=None)
    args = p.parse_args()

    if args.mode == "build_pairs":
        run_build_pairs(args)
    elif args.mode == "score":
        assert args.out, "--out required"
        run_score(args)
    else:
        run_analyze(args)


if __name__ == "__main__":
    main()
