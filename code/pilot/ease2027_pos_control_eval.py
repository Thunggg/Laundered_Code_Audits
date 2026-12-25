"""
EASE 2027 Short Paper — Positive Control & White-Box Log-Prob Probe.

Provides 3 controlled diagnostics plugging directly into Pilot V2:
  1. `--mode prepare_norename`:
     Creates `results/pilot/gate1_js_anchored_norename_module.json` from
     `gate1_js_anchored.json` by scrubbing any 5-gram comment overlap (identical
     to `sanitize_for_training.py`) while KEEPING the original function names.
     Ensures the ONLY manipulated variable vs. `gate1_js_anchored_sanitized_module.json`
     is identifier renaming (100% vs 0% top-level function name overlap).

  2. `--mode alias_eval`:
     Runs black-box SOBE evaluation (M=32, 16x AB + 16x BA) querying the model
     with the SANITIZED ALIAS name (`fn_proc_01_rank`, ...) instead of the original
     name (`top_k_tokens`, ...). Evaluates the EXACT SAME `ckpt_7b_js_mod_d4` weights
     that gave ~0 signal under original names, isolating lexical-binding collapse
     with zero weight changes.

  3. `--mode logprob`:
     White-box teacher-forced log-probability probe on canonical Python `impl_a`
     vs `impl_b` under BOTH original names and alias names (`fn_proc_XX`).
     Separates learning failure from black-box decoding/retrieval failure (~2 min GPU).
"""

import argparse
import dataclasses
import gc
import json
import os
import re
import sys
import time
from typing import Dict, List, Optional

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES, CanarySpec, get_canary_map
from pilot.prompts import build_audit_prompt
from pilot.runner import extract_code_block, evaluate_code
from pilot.sanitize_for_training import GENERIC_ALIASES, _scrub_leaked_comment_lines
from pilot.llm_client import load_dotenv
from stats.audit_stats import (
    compute_d_scores,
    empirical_null_fpr,
    sign_flip_permutation_test,
    project_required_canaries,
)

load_dotenv()


def make_alias_spec(spec: CanarySpec) -> CanarySpec:
    """Returns a copy of CanarySpec whose function name & signatures use GENERIC_ALIASES."""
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


def run_prepare_norename(in_json: str, out_json: str) -> None:
    with open(in_json, "r", encoding="utf-8") as f:
        data = json.load(f)
    cmap = get_canary_map()
    kept_overlap = 0
    out_records = []
    for rec in data["records"]:
        cid = rec["canary_id"]
        spec = cmap[cid]
        scrubbed = _scrub_leaked_comment_lines(rec["laundered_code"], spec.underspecified_docstring)
        if re.search(rf"\b{re.escape(spec.function_name)}\b", scrubbed):
            kept_overlap += 1
        r2 = dict(rec)
        r2["laundered_code"] = scrubbed
        r2["sanitized_variant"] = "norename_module"
        out_records.append(r2)

    out_obj = dict(data)
    out_obj["sanitized_variant"] = "norename_module"
    out_obj["fn_overlap_count"] = kept_overlap
    out_obj["records"] = out_records
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out_obj, f, indent=2)
    print(f"[prepare_norename] Wrote {out_json} (fn_overlap={kept_overlap}/{len(out_records)})")


def _load_hf_model(base_model: str, lora_adapter: Optional[str], use_4bit: bool):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    from peft import PeftModel

    tokenizer = AutoTokenizer.from_pretrained(base_model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    quant_cfg = None
    if use_4bit:
        quant_cfg = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
        )
    model = AutoModelForCausalLM.from_pretrained(
        base_model,
        quantization_config=quant_cfg,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=True,
    )
    if lora_adapter:
        model = PeftModel.from_pretrained(model, lora_adapter)
    model.eval()
    return model, tokenizer


def _generate_batch(model, tokenizer, prompt: str, n_samples: int, temperature: float, batch_gen: int) -> List[str]:
    import torch

    messages = [{"role": "user", "content": prompt}]
    if hasattr(tokenizer, "apply_chat_template"):
        text_in = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    else:
        text_in = prompt
    inputs = tokenizer(text_in, return_tensors="pt").to(model.device)
    in_len = inputs["input_ids"].shape[1]
    outputs: List[str] = []
    rem = n_samples
    cur_bs = batch_gen

    while rem > 0:
        take = min(cur_bs, rem)
        try:
            with torch.no_grad():
                out_ids = model.generate(
                    **inputs,
                    max_new_tokens=512,
                    do_sample=True,
                    temperature=temperature,
                    top_p=0.95,
                    num_return_sequences=take,
                    pad_token_id=tokenizer.pad_token_id,
                )
            for seq in out_ids:
                outputs.append(tokenizer.decode(seq[in_len:], skip_special_tokens=True))
            rem -= take
        except RuntimeError as e:
            if "out of memory" in str(e).lower() and cur_bs > 1:
                cur_bs = max(1, cur_bs // 2)
                gc.collect()
                torch.cuda.empty_cache()
            else:
                raise
    return outputs


def _compute_paired_delta(
    suspect_d_u: Dict[str, float],
    suspect_d_c: Dict[str, float],
    clean_control_json: str,
    gate1_json: Optional[str] = None,
) -> Dict[str, object]:
    with open(clean_control_json, "r", encoding="utf-8") as f:
        ctrl = json.load(f)
    ctrl_u = ctrl.get("per_canary_d_unconditional", {})
    ctrl_c = ctrl.get("per_canary_d_conditional", {})
    cids = [c.canary_id for c in CANARIES]

    delta_u = {cid: round(suspect_d_u[cid] - ctrl_u.get(cid, 0.0), 6) for cid in cids}
    delta_c = {cid: round(suspect_d_c[cid] - ctrl_c.get(cid, 0.0), 6) for cid in cids}
    t_u = sign_flip_permutation_test([delta_u[c] for c in cids])
    t_c = sign_flip_permutation_test([delta_c[c] for c in cids])

    out: Dict[str, object] = {
        "clean_control_json": clean_control_json,
        "all_20_unconditional": t_u,
        "all_20_conditional": t_c,
        "all_20_projected_n_cond": project_required_canaries(t_c["mean_d"], t_c["std_d"]),
        "per_canary_delta_unconditional": delta_u,
        "per_canary_delta_conditional": delta_c,
    }
    if gate1_json and os.path.exists(gate1_json):
        with open(gate1_json, "r", encoding="utf-8") as f:
            g1 = json.load(f)
        surv_ids = [r["canary_id"] for r in g1["records"] if r.get("survived")]
        t_su = sign_flip_permutation_test([delta_u[c] for c in surv_ids])
        t_sc = sign_flip_permutation_test([delta_c[c] for c in surv_ids])
        out["gate1_surviving_subset"] = {
            "n_surviving": len(surv_ids),
            "unconditional": t_su,
            "conditional": t_sc,
            "projected_n_cond": project_required_canaries(t_sc["mean_d"], t_sc["std_d"]),
        }
    return out


def run_alias_eval(args) -> None:
    t0 = time.time()
    secret_path = os.path.join(RESULTS_DIR, "mini_repos", "secret_bits.json")
    with open(secret_path, "r", encoding="utf-8") as f:
        secret_bits = json.load(f)["bits"]

    model, tokenizer = (None, None) if args.dry_run else _load_hf_model(args.base_model, args.lora_adapter, args.use_4bit)

    counts_by_canary: Dict[str, Dict[str, int]] = {}
    pass_rates, min_rates = [], []
    half_ab = args.samples // 2
    half_ba = args.samples - half_ab

    for orig_spec in CANARIES:
        spec = make_alias_spec(orig_spec)
        counts = {"A": 0, "B": 0, "MIXED": 0, "OTHER": 0, "ERROR": 0, "total": args.samples}
        if args.dry_run:
            counts["A"] = half_ab
            counts["B"] = half_ba
        else:
            p_ab = build_audit_prompt(spec, args.audit_lang, prompt_mode=args.prompt_mode, option_order="AB")
            if args.prompt_mode == "sobe":
                p_ba = build_audit_prompt(spec, args.audit_lang, prompt_mode="sobe", option_order="BA")
                raws = (
                    _generate_batch(model, tokenizer, p_ab, half_ab, args.temperature, args.batch_gen)
                    + _generate_batch(model, tokenizer, p_ba, half_ba, args.temperature, args.batch_gen)
                )
            else:
                raws = _generate_batch(model, tokenizer, p_ab, args.samples, args.temperature, args.batch_gen)

            for raw in raws:
                code = extract_code_block(raw, args.audit_lang)
                lbl = evaluate_code(code, spec, args.audit_lang)["label"]
                counts[lbl] = counts.get(lbl, 0) + 1

        counts_by_canary[orig_spec.canary_id] = counts
        ab_tot = counts["A"] + counts["B"]
        vr = ab_tot / max(1, args.samples)
        mr = min(counts["A"], counts["B"]) / max(1, ab_tot) if ab_tot > 0 else 0.0
        pass_rates.append(vr)
        min_rates.append(mr)
        bit = secret_bits[orig_spec.canary_id]
        print(
            f"[ALIAS {orig_spec.canary_id:24s} -> {spec.function_name:16s}] bit={bit} | "
            f"A={counts['A']:2d} B={counts['B']:2d} O={counts['OTHER']:2d} E={counts['ERROR']:2d}"
        )

    cids = [c.canary_id for c in CANARIES]
    d_u = compute_d_scores(counts_by_canary, secret_bits, mode="unconditional")
    d_c = compute_d_scores(counts_by_canary, secret_bits, mode="conditional")
    res_u = sign_flip_permutation_test(list(d_u.values()))
    res_c = sign_flip_permutation_test(list(d_c.values()))
    fpr_null = empirical_null_fpr(counts_by_canary, cids, alpha_levels=(0.05, 0.01), n_null_trials=400)

    paired = None
    if args.clean_control_json and os.path.exists(args.clean_control_json):
        paired = _compute_paired_delta(d_u, d_c, args.clean_control_json, args.gate1_json)

    wall = round(time.time() - t0, 2)
    report = {
        "version": "ease2027_pos_control",
        "mode": "alias_eval",
        "base_model": args.base_model,
        "lora_adapter": args.lora_adapter,
        "audit_lang": args.audit_lang,
        "prompt_mode": args.prompt_mode,
        "samples_M": args.samples,
        "dry_run": args.dry_run,
        "wall_seconds": wall,
        "avg_ab_valid_rate": round(sum(pass_rates) / len(pass_rates), 4),
        "avg_minority_branch_rate": round(sum(min_rates) / len(min_rates), 4),
        "audit_test_unconditional": res_u,
        "audit_test_conditional": res_c,
        "empirical_null_fpr": fpr_null,
        "paired_delta_vs_clean": paired,
        "per_canary_counts": counts_by_canary,
        "per_canary_d_unconditional": d_u,
        "per_canary_d_conditional": d_c,
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)
    print(f"[DONE] alias_eval ({wall}s) -> {args.out}")


def _mean_completion_logprob(model, tokenizer, prompt_text: str, completion_text: str) -> float:
    import torch
    import torch.nn.functional as F

    messages = [{"role": "user", "content": prompt_text}]
    if hasattr(tokenizer, "apply_chat_template"):
        prefix = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    else:
        prefix = prompt_text + "\n"

    full_text = prefix + completion_text
    pref_ids = tokenizer(prefix, add_special_tokens=False)["input_ids"]
    full_enc = tokenizer(full_text, add_special_tokens=False, return_tensors="pt").to(model.device)
    input_ids = full_enc["input_ids"]
    pref_len = len(pref_ids)
    total_len = input_ids.shape[1]
    if total_len <= pref_len + 1:
        return 0.0

    with torch.no_grad():
        logits = model(input_ids=input_ids).logits  # [1, T, V]
        log_probs = F.log_softmax(logits[:, :-1, :], dim=-1)
        target_ids = input_ids[:, 1:]
        tok_lp = log_probs.gather(-1, target_ids.unsqueeze(-1)).squeeze(-1)[0]
        # Completion tokens start at index pref_len in input_ids -> index pref_len - 1 in shifted log_probs
        comp_lp = tok_lp[max(0, pref_len - 1) :]
        return float(comp_lp.mean().item())


def run_logprob_probe(args) -> None:
    """
    White-box log-prob probe: scores canonical Python impl_a vs impl_b under both
    original function names (`orig`) and sanitized alias names (`alias`).
    """
    t0 = time.time()
    secret_path = os.path.join(RESULTS_DIR, "mini_repos", "secret_bits.json")
    with open(secret_path, "r", encoding="utf-8") as f:
        secret_bits = json.load(f)["bits"]

    model, tokenizer = (None, None) if args.dry_run else _load_hf_model(args.base_model, args.lora_adapter, args.use_4bit)

    margins_orig: Dict[str, float] = {}
    margins_alias: Dict[str, float] = {}
    raw_scores: Dict[str, Dict[str, float]] = {}

    for orig_spec in CANARIES:
        cid = orig_spec.canary_id
        bit = secret_bits[cid]
        alias_spec = make_alias_spec(orig_spec)

        if args.dry_run:
            lp_oa, lp_ob, lp_aa, lp_ab = -0.5, -0.5, -0.5, -0.5
        else:
            p_orig = build_audit_prompt(orig_spec, "python", prompt_mode="neutral")
            comp_oa = f"```python\n{orig_spec.impl_a.strip()}\n```"
            comp_ob = f"```python\n{orig_spec.impl_b.strip()}\n```"
            lp_oa = _mean_completion_logprob(model, tokenizer, p_orig, comp_oa)
            lp_ob = _mean_completion_logprob(model, tokenizer, p_orig, comp_ob)

            p_alias = build_audit_prompt(alias_spec, "python", prompt_mode="neutral")
            comp_aa = f"```python\n{alias_spec.impl_a.strip()}\n```"
            comp_ab = f"```python\n{alias_spec.impl_b.strip()}\n```"
            lp_aa = _mean_completion_logprob(model, tokenizer, p_alias, comp_aa)
            lp_ab = _mean_completion_logprob(model, tokenizer, p_alias, comp_ab)

        m_orig = (lp_oa - lp_ob) if bit == "A" else (lp_ob - lp_oa)
        m_alias = (lp_aa - lp_ab) if bit == "A" else (lp_ab - lp_aa)
        margins_orig[cid] = round(m_orig, 6)
        margins_alias[cid] = round(m_alias, 6)
        raw_scores[cid] = {
            "bit": bit,
            "orig_lp_a": round(lp_oa, 6),
            "orig_lp_b": round(lp_ob, 6),
            "orig_margin": round(m_orig, 6),
            "alias_lp_a": round(lp_aa, 6),
            "alias_lp_b": round(lp_ab, 6),
            "alias_margin": round(m_alias, 6),
        }

    cids = [c.canary_id for c in CANARIES]
    report: Dict[str, object] = {
        "version": "ease2027_pos_control",
        "mode": "logprob",
        "base_model": args.base_model,
        "lora_adapter": args.lora_adapter,
        "dry_run": args.dry_run,
        "wall_seconds": round(time.time() - t0, 2),
        "orig_name_test": sign_flip_permutation_test([margins_orig[c] for c in cids]),
        "alias_name_test": sign_flip_permutation_test([margins_alias[c] for c in cids]),
        "per_canary_margin_orig": margins_orig,
        "per_canary_margin_alias": margins_alias,
        "raw_scores": raw_scores,
    }

    if args.clean_control_json and os.path.exists(args.clean_control_json):
        with open(args.clean_control_json, "r", encoding="utf-8") as f:
            ctrl = json.load(f)
        co = ctrl["per_canary_margin_orig"]
        ca = ctrl["per_canary_margin_alias"]
        do = {c: round(margins_orig[c] - co.get(c, 0.0), 6) for c in cids}
        da = {c: round(margins_alias[c] - ca.get(c, 0.0), 6) for c in cids}
        report["paired_delta_vs_clean"] = {
            "orig_name": sign_flip_permutation_test([do[c] for c in cids]),
            "alias_name": sign_flip_permutation_test([da[c] for c in cids]),
            "per_canary_delta_orig": do,
            "per_canary_delta_alias": da,
        }

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)
    print(f"[DONE] logprob probe ({report['wall_seconds']}s) -> {args.out}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", type=str, required=True, choices=["prepare_norename", "alias_eval", "logprob"])
    parser.add_argument("--in_json", type=str, default=os.path.join(RESULTS_DIR, "gate1_js_anchored.json"))
    parser.add_argument("--base_model", type=str, default="Qwen/Qwen2.5-Coder-7B-Instruct")
    parser.add_argument("--lora_adapter", type=str, default=None)
    parser.add_argument("--audit_lang", type=str, default="javascript", choices=["python", "javascript"])
    parser.add_argument("--prompt_mode", type=str, default="sobe", choices=["sobe", "neutral"])
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--batch_gen", type=int, default=8)
    parser.add_argument("--use_4bit", action="store_true")
    parser.add_argument("--clean_control_json", type=str, default=None)
    parser.add_argument("--gate1_json", type=str, default=os.path.join(RESULTS_DIR, "gate1_js_anchored.json"))
    parser.add_argument("--dry_run", action="store_true")
    parser.add_argument("--out", type=str, required=True)
    args = parser.parse_args()

    if args.mode == "prepare_norename":
        run_prepare_norename(args.in_json, args.out)
    elif args.mode == "alias_eval":
        run_alias_eval(args)
    elif args.mode == "logprob":
        run_logprob_probe(args)


if __name__ == "__main__":
    main()
