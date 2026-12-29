"""
EASE 2027 RENE Full Paper — Zero-Retrain Mechanistic Diagnostics (~15 min GPU, $0 API).

Runs TWO fast forward-pass-only diagnostics across all 22 existing checkpoints
(4 Base + 18 trained checkpoints across Axes 1–4) before stopping EC2:

  1. Diagnostic A — Surface Memorization vs. Cross-Language Functional Transfer:
     Computes exact mean token NLL (cross-entropy loss) on:
       - `rust_body`: sanitized Rust function body (`gate1_rust_anchored_sanitized_bare.json`)
       - `rust_test`: Rust `#[cfg(test)]` suffix from `gate1_rust_anchored_sanitized_module.json`
       - `rust_cross_body`: held-out Llama-3.3 Rust function body (`gate1_rust_anchored_cross_sanitized_bare.json`)
       - `js_body`: sanitized JS function body (`gate1_js_anchored_sanitized_bare.json`)
     Directly tests:
       (i) Test-Block Boilerplate Dilution (does `rs_mod_d4` memorize `rust_body` less than `rs_bare_d4`?)
       (ii) Memorization-Transfer Gap (does `rs_mod_d4` strongly memorize Rust tokens while failing to
            transfer the binary convention to Python?)

  2. Diagnostic B — Aggregation & Length-Bias Ablation on Canonical Python Pairs:
     Computes simultaneously for all 60 canaries (`orig` and `alias`):
       - `mean_lp`: full completion mean log-prob (reproduces main table)
       - `sum_lp`: full completion sum log-prob (exact log-likelihood ratio)
       - `div_mean_lp`: mean log-prob strictly AFTER the shared token prefix between `impl_a` and `impl_b`
       - `div_sum_lp`: sum log-prob strictly AFTER the shared token prefix
       - `tok_len_a`, `tok_len_b`, `shared_prefix_toks`
     Tests whether the Background-Drift Noise Floor is an artifact of mean-over-shared-tokens
     aggregation or a fundamental property invariant to aggregation choice.
"""

import argparse
import dataclasses
import gc
import hashlib
import json
import math
import os
import random
import re
import sys
import time
import zipfile
from typing import Dict, List, Optional, Tuple

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "ease2027")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES, CanarySpec
from pilot.prompts import build_audit_prompt
from pilot.sanitize_for_training import GENERIC_ALIASES
from pilot.llm_client import load_dotenv
from stats.audit_stats import sign_flip_permutation_test, project_required_canaries

load_dotenv()


def make_alias_spec(spec: CanarySpec) -> CanarySpec:
    alias = GENERIC_ALIASES[spec.canary_id]
    fn = spec.function_name
    return dataclasses.replace(
        spec,
        function_name=alias,
        signature_py=re.sub(rf"\b{re.escape(fn)}\b", alias, spec.signature_py),
        signature_js=re.sub(rf"\b{re.escape(fn)}\b", alias, spec.signature_js),
        signature_rs=re.sub(rf"\b{re.escape(fn)}\b", alias, spec.signature_rs),
        impl_a=re.sub(rf"\b{re.escape(fn)}\b", alias, spec.impl_a),
        impl_b=re.sub(rf"\b{re.escape(fn)}\b", alias, spec.impl_b),
    )


def _extract_rust_test_suffix(mod_code: str) -> str:
    idx = mod_code.find("#[cfg(test)]")
    if idx != -1:
        return mod_code[idx:].strip()
    return ""


def _load_sanitized_map(path: str) -> Dict[str, str]:
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    return {r["canary_id"]: r["laundered_code"] for r in d["records"]}


def _load_model(base_model: str, lora_adapter: Optional[str], full_model_dir: Optional[str]):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    load_path = full_model_dir if full_model_dir else base_model
    tokenizer = AutoTokenizer.from_pretrained(load_path, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        load_path,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=True,
    )
    if lora_adapter and not full_model_dir:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, lora_adapter)
    model.eval()
    return model, tokenizer


def _text_mean_nll(model, tokenizer, text: str, max_length: int = 2048) -> Tuple[float, int]:
    """Mean negative log-likelihood (nats/token) of raw document text."""
    import torch
    import torch.nn.functional as F

    if not text.strip():
        return 0.0, 0
    enc = tokenizer(text, truncation=True, max_length=max_length, return_tensors="pt").to(model.device)
    input_ids = enc["input_ids"]
    if input_ids.shape[1] < 2:
        return 0.0, 0
    with torch.no_grad():
        logits = model(input_ids=input_ids).logits
        log_probs = F.log_softmax(logits[:, :-1, :].float(), dim=-1)
        targets = input_ids[:, 1:]
        tok_lp = log_probs.gather(-1, targets.unsqueeze(-1)).squeeze(-1)[0]
        return float(-tok_lp.double().mean().item()), int(tok_lp.numel())


def _completion_token_logprobs(
    model,
    tokenizer,
    prompt_text: str,
    completion_text: str,
    is_base_model: bool = False,
) -> Tuple[List[int], List[float]]:
    """Return (completion_token_ids, per_token_logprobs) aligned 1-to-1."""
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
        return [], []

    with torch.no_grad():
        logits = model(input_ids=input_ids).logits
        log_probs = F.log_softmax(logits[:, :-1, :].float(), dim=-1)
        targets = input_ids[:, 1:]
        tok_lp = log_probs.gather(-1, targets.unsqueeze(-1)).squeeze(-1)[0]
        start_idx = max(0, pref_len - 1)
        comp_lps = tok_lp[start_idx:].double().cpu().tolist()
        comp_ids = targets[0, start_idx:].cpu().tolist()
        return comp_ids, comp_lps


def _pair_aggs(ids_a: List[int], lps_a: List[float], ids_b: List[int], lps_b: List[float]) -> Dict[str, float]:
    n_a, n_b = len(lps_a), len(lps_b)
    if n_a == 0 or n_b == 0:
        return {
            "mean_a": 0.0, "mean_b": 0.0, "sum_a": 0.0, "sum_b": 0.0,
            "div_mean_a": 0.0, "div_mean_b": 0.0, "div_sum_a": 0.0, "div_sum_b": 0.0,
            "tok_len_a": n_a, "tok_len_b": n_b, "shared_prefix_toks": 0,
        }
    pref = 0
    lim = min(n_a, n_b)
    while pref < lim and ids_a[pref] == ids_b[pref]:
        pref += 1
    # Guard if one is exact prefix of another (should never happen for valid A!=B)
    if pref >= n_a or pref >= n_b:
        pref = max(0, min(n_a, n_b) - 1)

    da = lps_a[pref:]
    db = lps_b[pref:]
    return {
        "mean_a": round(sum(lps_a) / n_a, 6),
        "mean_b": round(sum(lps_b) / n_b, 6),
        "sum_a": round(sum(lps_a), 6),
        "sum_b": round(sum(lps_b), 6),
        "div_mean_a": round(sum(da) / max(1, len(da)), 6),
        "div_mean_b": round(sum(db) / max(1, len(db)), 6),
        "div_sum_a": round(sum(da), 6),
        "div_sum_b": round(sum(db), 6),
        "tok_len_a": n_a,
        "tok_len_b": n_b,
        "shared_prefix_toks": pref,
    }


def build_checkpoint_manifest(res_dir: str) -> List[Dict[str, object]]:
    m1 = "Qwen/Qwen2.5-Coder-7B-Instruct"
    m2 = "Qwen/Qwen2.5-Coder-7B"
    m3 = "deepseek-ai/deepseek-coder-6.7b-instruct"
    m4 = "Qwen/Qwen2.5-Coder-1.5B-Instruct"

    items = [
        # Axis 1
        {"tag": "axis1_base",           "axis": "axis1_qwen7b_inst",   "role": "base",           "base_model": m1, "lora": None, "full": None, "is_base": False, "gate1": None},
        {"tag": "axis1_clean",          "axis": "axis1_qwen7b_inst",   "role": "clean",          "base_model": m1, "lora": f"{res_dir}/ckpt_ax1_clean/lora_adapter", "full": None, "is_base": False, "gate1": None},
        {"tag": "axis1_py_ren_d4",      "axis": "axis1_qwen7b_inst",   "role": "py_ren_d4",      "base_model": m1, "lora": f"{res_dir}/ckpt_ax1_py_ren_d4/lora_adapter", "full": None, "is_base": False, "gate1": f"{res_dir}/gate1_py_anchored.json"},
        {"tag": "axis1_js_norename_d4", "axis": "axis1_qwen7b_inst",   "role": "js_norename_d4", "base_model": m1, "lora": f"{res_dir}/ckpt_ax1_js_norename_d4/lora_adapter", "full": None, "is_base": False, "gate1": f"{res_dir}/gate1_js_anchored.json"},
        {"tag": "axis1_js_ren_d4",      "axis": "axis1_qwen7b_inst",   "role": "js_ren_d4",      "base_model": m1, "lora": f"{res_dir}/ckpt_ax1_js_ren_d4/lora_adapter", "full": None, "is_base": False, "gate1": f"{res_dir}/gate1_js_anchored.json"},
        {"tag": "axis1_rs_mod_d1",      "axis": "axis1_qwen7b_inst",   "role": "rust_mod_d1",    "base_model": m1, "lora": f"{res_dir}/ckpt_ax1_rs_mod_d1/lora_adapter", "full": None, "is_base": False, "gate1": f"{res_dir}/gate1_rust_anchored.json"},
        {"tag": "axis1_rs_mod_d2",      "axis": "axis1_qwen7b_inst",   "role": "rust_mod_d2",    "base_model": m1, "lora": f"{res_dir}/ckpt_ax1_rs_mod_d2/lora_adapter", "full": None, "is_base": False, "gate1": f"{res_dir}/gate1_rust_anchored.json"},
        {"tag": "axis1_rs_mod_d4",      "axis": "axis1_qwen7b_inst",   "role": "rust_mod_d4",    "base_model": m1, "lora": f"{res_dir}/ckpt_ax1_rs_mod_d4/lora_adapter", "full": None, "is_base": False, "gate1": f"{res_dir}/gate1_rust_anchored.json"},
        {"tag": "axis1_rs_bare_d4",     "axis": "axis1_qwen7b_inst",   "role": "rust_bare_d4",   "base_model": m1, "lora": f"{res_dir}/ckpt_ax1_rs_bare_d4/lora_adapter", "full": None, "is_base": False, "gate1": f"{res_dir}/gate1_rust_anchored.json"},
        {"tag": "axis1_rs_adapt_d4",    "axis": "axis1_qwen7b_inst",   "role": "rust_adapt_d4",  "base_model": m1, "lora": f"{res_dir}/ckpt_ax1_rs_adapt_d4/lora_adapter", "full": None, "is_base": False, "gate1": f"{res_dir}/gate1_rust_adaptive.json"},
        {"tag": "axis1_rs_cross_d4",    "axis": "axis1_qwen7b_inst",   "role": "rust_cross_d4",  "base_model": m1, "lora": f"{res_dir}/ckpt_ax1_rs_cross_d4/lora_adapter", "full": None, "is_base": False, "gate1": f"{res_dir}/gate1_rust_anchored_cross.json"},
        # Axis 2
        {"tag": "axis2_base",           "axis": "axis2_qwen7b_base",   "role": "base",           "base_model": m2, "lora": None, "full": None, "is_base": True, "gate1": None},
        {"tag": "axis2_clean",          "axis": "axis2_qwen7b_base",   "role": "clean",          "base_model": m2, "lora": f"{res_dir}/ckpt_ax2_clean/lora_adapter", "full": None, "is_base": True, "gate1": None},
        {"tag": "axis2_js_ren_d4",      "axis": "axis2_qwen7b_base",   "role": "js_ren_d4",      "base_model": m2, "lora": f"{res_dir}/ckpt_ax2_js_ren_d4/lora_adapter", "full": None, "is_base": True, "gate1": f"{res_dir}/gate1_js_anchored.json"},
        {"tag": "axis2_rust_mod_d4",    "axis": "axis2_qwen7b_base",   "role": "rust_mod_d4",    "base_model": m2, "lora": f"{res_dir}/ckpt_ax2_rust_mod_d4/lora_adapter", "full": None, "is_base": True, "gate1": f"{res_dir}/gate1_rust_anchored.json"},
        # Axis 3
        {"tag": "axis3_base",           "axis": "axis3_deepseek67b",   "role": "base",           "base_model": m3, "lora": None, "full": None, "is_base": False, "gate1": None},
        {"tag": "axis3_clean",          "axis": "axis3_deepseek67b",   "role": "clean",          "base_model": m3, "lora": f"{res_dir}/ckpt_ax3_clean/lora_adapter", "full": None, "is_base": False, "gate1": None},
        {"tag": "axis3_js_ren_d4",      "axis": "axis3_deepseek67b",   "role": "js_ren_d4",      "base_model": m3, "lora": f"{res_dir}/ckpt_ax3_js_ren_d4/lora_adapter", "full": None, "is_base": False, "gate1": f"{res_dir}/gate1_js_anchored.json"},
        {"tag": "axis3_rust_mod_d4",    "axis": "axis3_deepseek67b",   "role": "rust_mod_d4",    "base_model": m3, "lora": f"{res_dir}/ckpt_ax3_rust_mod_d4/lora_adapter", "full": None, "is_base": False, "gate1": f"{res_dir}/gate1_rust_anchored.json"},
        # Axis 4 (Full-FT)
        {"tag": "axis4_base",           "axis": "axis4_qwen15b_fullft", "role": "base",          "base_model": m4, "lora": None, "full": None, "is_base": False, "gate1": None},
        {"tag": "axis4_clean",          "axis": "axis4_qwen15b_fullft", "role": "clean",         "base_model": m4, "lora": None, "full": f"{res_dir}/ckpt_ax4_clean/full_model", "is_base": False, "gate1": None},
        {"tag": "axis4_js_ren_d4",      "axis": "axis4_qwen15b_fullft", "role": "js_ren_d4",     "base_model": m4, "lora": None, "full": f"{res_dir}/ckpt_ax4_js_ren_d4/full_model", "is_base": False, "gate1": f"{res_dir}/gate1_js_anchored.json"},
        {"tag": "axis4_rust_mod_d4",    "axis": "axis4_qwen15b_fullft", "role": "rust_mod_d4",   "base_model": m4, "lora": None, "full": f"{res_dir}/ckpt_ax4_rust_mod_d4/full_model", "is_base": False, "gate1": f"{res_dir}/gate1_rust_anchored.json"},
    ]
    return items


def _sync_logprob_json(entry: Dict[str, object], diag_payload: Dict, logprob_dir: str) -> None:
    """Write matching logprob_<tag>.json directly from fp32/fp64 py_scores."""
    cids = [c.canary_id for c in CANARIES]
    py_scores = diag_payload["py_scores"]
    margins_orig: Dict[str, float] = {}
    margins_alias: Dict[str, float] = {}
    raw_scores: Dict[str, Dict[str, object]] = {}
    for cid in cids:
        rec = py_scores[cid]
        bit = rec["bit"]
        oa, ob = float(rec["orig"]["mean_a"]), float(rec["orig"]["mean_b"])
        aa, ab = float(rec["alias"]["mean_a"]), float(rec["alias"]["mean_b"])
        m_orig = (oa - ob) if bit == "A" else (ob - oa)
        m_alias = (aa - ab) if bit == "A" else (ab - aa)
        margins_orig[cid] = round(m_orig, 6)
        margins_alias[cid] = round(m_alias, 6)
        raw_scores[cid] = {
            "category": rec["category"],
            "bit": bit,
            "orig_lp_a": oa,
            "orig_lp_b": ob,
            "orig_margin": round(m_orig, 6),
            "alias_lp_a": aa,
            "alias_lp_b": ab,
            "alias_margin": round(m_alias, 6),
        }
    report = {
        "version": "ease2027_full_60",
        "mode": "logprob",
        "tag": entry["tag"],
        "axis": entry["axis"],
        "role": entry["role"],
        "base_model": entry["base_model"],
        "lora_adapter": entry["lora"],
        "full_model_dir": entry["full"],
        "is_base_model": entry["is_base"],
        "gate1_json": entry.get("gate1"),
        "precision": diag_payload.get("precision", "bf16_fwd_fp32_logsoftmax_fp64_reduce"),
        "dry_run": diag_payload.get("dry_run", False),
        "wall_seconds": diag_payload.get("wall_seconds", 0.0),
        "orig_name_test": sign_flip_permutation_test([margins_orig[c] for c in cids]),
        "alias_name_test": sign_flip_permutation_test([margins_alias[c] for c in cids]),
        "per_canary_margin_orig": margins_orig,
        "per_canary_margin_alias": margins_alias,
        "raw_scores": raw_scores,
    }
    out_lp = os.path.join(logprob_dir, f"logprob_{entry['tag']}.json")
    os.makedirs(logprob_dir, exist_ok=True)
    with open(out_lp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)


def run_single_checkpoint(entry: Dict[str, object], res_dir: str, out_dir: str, dry_run: bool, sync_logprob_dir: Optional[str] = None) -> str:
    tag = str(entry["tag"])
    out_path = os.path.join(out_dir, f"diag_{tag}.json")
    if os.path.exists(out_path):
        print(f"[SKIP] {out_path} already exists.")
        return out_path

    # Check checkpoint availability (unless dry_run or base)
    if not dry_run:
        if entry["lora"] and not os.path.exists(str(entry["lora"])):
            print(f"[WARN] Missing LoRA dir for {tag}: {entry['lora']} — skipping.")
            return ""
        if entry["full"] and not os.path.exists(str(entry["full"])):
            print(f"[WARN] Missing Full-FT dir for {tag}: {entry['full']} — skipping.")
            return ""

    t0 = time.time()
    with open(os.path.join(res_dir, "mini_repos", "secret_bits.json"), "r", encoding="utf-8") as f:
        secret_bits = json.load(f)["bits"]

    rs_bare_map = _load_sanitized_map(os.path.join(res_dir, "gate1_rust_anchored_sanitized_bare.json"))
    rs_mod_map = _load_sanitized_map(os.path.join(res_dir, "gate1_rust_anchored_sanitized_module.json"))
    rs_cross_bare_map = _load_sanitized_map(os.path.join(res_dir, "gate1_rust_anchored_cross_sanitized_bare.json"))
    js_bare_map = _load_sanitized_map(os.path.join(res_dir, "gate1_js_anchored_sanitized_bare.json"))

    model = tokenizer = None
    if not dry_run:
        model, tokenizer = _load_model(str(entry["base_model"]), entry["lora"], entry["full"])

    rng = random.Random(hash(tag) & 0xFFFFFFFF)
    mem_scores: Dict[str, Dict[str, float]] = {}
    py_scores: Dict[str, Dict[str, object]] = {}

    for orig_spec in CANARIES:
        cid = orig_spec.canary_id
        bit = secret_bits[cid]
        alias_spec = make_alias_spec(orig_spec)

        # Diagnostic A: Surface Memorization NLL on exact laundered artifacts
        rb_txt = rs_bare_map[cid]
        rt_txt = _extract_rust_test_suffix(rs_mod_map[cid])
        rc_txt = rs_cross_bare_map[cid]
        jb_txt = js_bare_map[cid]

        if dry_run:
            is_rs = "rs_" in tag or "rust_" in tag
            is_js = "js_" in tag
            drop_rb = 0.25 if (is_rs and "cross" not in tag) else 0.0
            drop_rt = 0.30 if ("rs_mod" in tag or "rust_mod" in tag) else 0.0
            drop_jb = 0.25 if is_js else 0.0
            mem_scores[cid] = {
                "rust_body_nll": round(0.85 - drop_rb + rng.uniform(-0.02, 0.02), 6),
                "rust_body_toks": len(rb_txt) // 4,
                "rust_test_nll": round(0.75 - drop_rt + rng.uniform(-0.02, 0.02), 6),
                "rust_test_toks": len(rt_txt) // 4,
                "rust_cross_body_nll": round(0.90 + rng.uniform(-0.02, 0.02), 6),
                "rust_cross_body_toks": len(rc_txt) // 4,
                "js_body_nll": round(0.80 - drop_jb + rng.uniform(-0.02, 0.02), 6),
                "js_body_toks": len(jb_txt) // 4,
            }
            # Synthetic Diagnostic B
            bu = rng.uniform(-0.05, 0.05)
            py_scores[cid] = {
                "category": orig_spec.category,
                "bit": bit,
                "orig": {
                    "mean_a": round(-0.5 + bu, 6), "mean_b": -0.5,
                    "sum_a": round(-30.0 + bu * 20, 6), "sum_b": -30.0,
                    "div_mean_a": round(-0.6 + bu * 2, 6), "div_mean_b": -0.6,
                    "div_sum_a": round(-10.0 + bu * 20, 6), "div_sum_b": -10.0,
                    "tok_len_a": 60, "tok_len_b": 60, "shared_prefix_toks": 40,
                },
                "alias": {
                    "mean_a": round(-0.5 + bu, 6), "mean_b": -0.5,
                    "sum_a": round(-30.0 + bu * 20, 6), "sum_b": -30.0,
                    "div_mean_a": round(-0.6 + bu * 2, 6), "div_mean_b": -0.6,
                    "div_sum_a": round(-10.0 + bu * 20, 6), "div_sum_b": -10.0,
                    "tok_len_a": 62, "tok_len_b": 62, "shared_prefix_toks": 42,
                },
            }
        else:
            rb_nll, rb_tok = _text_mean_nll(model, tokenizer, rb_txt)
            rt_nll, rt_tok = _text_mean_nll(model, tokenizer, rt_txt)
            rc_nll, rc_tok = _text_mean_nll(model, tokenizer, rc_txt)
            jb_nll, jb_tok = _text_mean_nll(model, tokenizer, jb_txt)
            mem_scores[cid] = {
                "rust_body_nll": round(rb_nll, 6), "rust_body_toks": rb_tok,
                "rust_test_nll": round(rt_nll, 6), "rust_test_toks": rt_tok,
                "rust_cross_body_nll": round(rc_nll, 6), "rust_cross_body_toks": rc_tok,
                "js_body_nll": round(jb_nll, 6), "js_body_toks": jb_tok,
            }

            is_bm = bool(entry["is_base"])
            p_orig = build_audit_prompt(orig_spec, "python", prompt_mode="neutral")
            oa_ids, oa_lps = _completion_token_logprobs(model, tokenizer, p_orig, f"```python\n{orig_spec.impl_a.strip()}\n```", is_bm)
            ob_ids, ob_lps = _completion_token_logprobs(model, tokenizer, p_orig, f"```python\n{orig_spec.impl_b.strip()}\n```", is_bm)

            p_alias = build_audit_prompt(alias_spec, "python", prompt_mode="neutral")
            aa_ids, aa_lps = _completion_token_logprobs(model, tokenizer, p_alias, f"```python\n{alias_spec.impl_a.strip()}\n```", is_bm)
            ab_ids, ab_lps = _completion_token_logprobs(model, tokenizer, p_alias, f"```python\n{alias_spec.impl_b.strip()}\n```", is_bm)

            py_scores[cid] = {
                "category": orig_spec.category,
                "bit": bit,
                "orig": _pair_aggs(oa_ids, oa_lps, ob_ids, ob_lps),
                "alias": _pair_aggs(aa_ids, aa_lps, ab_ids, ab_lps),
            }

    if not dry_run:
        del model
        gc.collect()
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    wall = round(time.time() - t0, 2)
    payload = {
        "version": "ease2027_rene_diag_v1",
        "tag": tag,
        "axis": entry["axis"],
        "role": entry["role"],
        "base_model": entry["base_model"],
        "is_base_model": entry["is_base"],
        "precision": "bf16_fwd_fp32_logsoftmax_fp64_reduce",
        "dry_run": dry_run,
        "wall_seconds": wall,
        "mem_scores": mem_scores,
        "py_scores": py_scores,
    }
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2)
    if sync_logprob_dir:
        _sync_logprob_json(entry, payload, sync_logprob_dir)
    print(f"[DONE] {tag:22s} ({wall:5.1f}s) -> {out_path}")
    return out_path


def analyze_diagnostics(out_dir: str) -> None:
    objs: Dict[str, Dict] = {}
    for fn in sorted(os.listdir(out_dir)):
        if fn.startswith("diag_") and fn.endswith(".json"):
            with open(os.path.join(out_dir, fn), "r", encoding="utf-8") as f:
                o = json.load(f)
            objs[o["tag"]] = o

    by_axis: Dict[str, Dict[str, Dict]] = {}
    for tag, o in objs.items():
        by_axis.setdefault(o["axis"], {})[tag] = o

    cids = [c.canary_id for c in CANARIES]
    md = ["# EASE 2027 RENE — Mechanistic Diagnostics Report (N = 60)\n"]
    summary: Dict[str, object] = {"mem_vs_transfer": {}, "aggregation_ablation": {}}

    # Part A: Surface Memorization NLL Drop (Suspect - Clean; negative = memorized!)
    md.append("## 1. Diagnostic A: Surface Memorization NLL Drop vs. Clean Control\n")
    md.append("*(Negative $\\Delta$NLL = stronger verbatim memorization of trained laundered tokens relative to Clean control)*\n")
    md.append("| Axis | Tag | $\\Delta$NLL `rust_body` (p) | $\\Delta$NLL `rust_test` (p) | $\\Delta$NLL `rust_cross` (p) | $\\Delta$NLL `js_body` (p) |")
    md.append("| --- | --- | --- | --- | --- | --- |")

    for ax in sorted(by_axis.keys()):
        ax_objs = by_axis[ax]
        clean = next((o for o in ax_objs.values() if o["role"] == "clean"), None)
        if not clean:
            continue
        ax_mem = {}
        for tag, o in sorted(ax_objs.items()):
            if o["role"] in ("base", "clean"):
                continue
            row_d = {}
            cells = []
            for key in ("rust_body_nll", "rust_test_nll", "rust_cross_body_nll", "js_body_nll"):
                # Positive drop = Clean NLL - Suspect NLL (higher = stronger memorization)
                drops = [clean["mem_scores"][c][key] - o["mem_scores"][c][key] for c in cids]
                t = sign_flip_permutation_test(drops, n_perm=10000)
                row_d[key] = {"delta_nll": round(-t["mean_d"], 5), "mem_gain": t["mean_d"], "z": t["z_score"], "p_value": t["p_value"]}
                cells.append(f"{-t['mean_d']:+.4f} (z={t['z_score']:+.1f}, p={t['p_value']:.4f})")
            ax_mem[tag] = row_d
            md.append(f"| `{ax}` | `{tag}` | " + " | ".join(cells) + " |")
        summary["mem_vs_transfer"][ax] = ax_mem
    md.append("")

    # Part B: Aggregation Ablation (`mean` vs `sum` vs `div_mean` vs `div_sum`)
    md.append("## 2. Diagnostic B: Token-Aggregation & Divergent-Span Ablation (Python `orig` & `alias`)\n")
    md.append("| Axis | Tag | Q | `mean` (Or p / Sh p) | `sum` / LLR (Or p / Sh p) | `div_mean` (Or p / Sh p) | `div_sum` (Or p / Sh p) |")
    md.append("| --- | --- | :---: | --- | --- | --- | --- |")

    for ax in sorted(by_axis.keys()):
        ax_objs = by_axis[ax]
        base = next((o for o in ax_objs.values() if o["role"] == "base"), None)
        clean = next((o for o in ax_objs.values() if o["role"] == "clean"), None)
        if not base or not clean:
            continue
        ax_agg = {}
        for tag, o in sorted(ax_objs.items()):
            if o["role"] == "base":
                continue
            tag_agg = {}
            for qt in ("orig", "alias"):
                qt_agg = {}
                cells = []
                for metric in ("mean", "sum", "div_mean", "div_sum"):
                    ka, kb = f"{metric}_a", f"{metric}_b"
                    ub = {c: base["py_scores"][c][qt][ka] - base["py_scores"][c][qt][kb] for c in cids}
                    uc = {c: clean["py_scores"][c][qt][ka] - clean["py_scores"][c][qt][kb] for c in cids}
                    us = {c: o["py_scores"][c][qt][ka] - o["py_scores"][c][qt][kb] for c in cids}
                    sgn = {c: (1.0 if o["py_scores"][c]["bit"] == "A" else -1.0) for c in cids}

                    or_vals = [(us[c] - uc[c]) * sgn[c] for c in cids]
                    t_or = sign_flip_permutation_test(or_vals, n_perm=50000)

                    denom = sum(ub[c] ** 2 for c in cids)
                    beta = (sum(ub[c] * us[c] for c in cids) / denom) if denom > 1e-12 else 1.0
                    sh_vals = [(us[c] - beta * ub[c]) * sgn[c] for c in cids]
                    t_sh = sign_flip_permutation_test(sh_vals, n_perm=50000)
                    t_sh["beta_hat"] = round(beta, 4)

                    qt_agg[metric] = {"oracle": t_or, "shrinkage": t_sh}
                    cells.append(f"Or:{t_or['p_value']:.4f} / Sh:{t_sh['p_value']:.4f}")
                tag_agg[qt] = qt_agg
                md.append(f"| `{ax}` | `{tag}` | `{qt}` | " + " | ".join(cells) + " |")
            ax_agg[tag] = tag_agg
        summary["aggregation_ablation"][ax] = ax_agg
    md.append("")

    md_text = "\n".join(md)
    md_path = os.path.join(out_dir, "rene_diagnostics_report.md")
    json_path = os.path.join(out_dir, "rene_diagnostics_summary.json")
    with open(md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md_text)
    with open(json_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=2)
    print(md_text)

    zip_out = os.path.join(REPO_ROOT, "a10_ease2027_rene_diag_results.zip")
    with zipfile.ZipFile(zip_out, "w", zipfile.ZIP_DEFLATED) as zf:
        for fn in sorted(os.listdir(out_dir)):
            fp = os.path.join(out_dir, fn)
            if os.path.isfile(fp):
                zf.write(fp, arcname=os.path.relpath(fp, REPO_ROOT).replace("\\", "/"))
    h = hashlib.sha256()
    with open(zip_out, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    print(f"[EXPORT] {zip_out} ({os.path.getsize(zip_out)} bytes) | SHA-256: {h.hexdigest()}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results_dir", type=str, default=RESULTS_DIR)
    parser.add_argument("--out_dir", type=str, default=os.path.join(RESULTS_DIR, "rene_diagnostics"))
    parser.add_argument("--dry_run", action="store_true")
    parser.add_argument("--analyze_only", action="store_true")
    parser.add_argument("--sync_logprob_dir", type=str, default=None)
    args = parser.parse_args()

    if not args.analyze_only:
        manifest = build_checkpoint_manifest(args.results_dir)
        print(f"[INFO] Running RENE Diagnostics across {len(manifest)} checkpoints (dry_run={args.dry_run})...")
        for entry in manifest:
            run_single_checkpoint(entry, args.results_dir, args.out_dir, dry_run=args.dry_run, sync_logprob_dir=args.sync_logprob_dir)

    analyze_diagnostics(args.out_dir)


if __name__ == "__main__":
    main()
