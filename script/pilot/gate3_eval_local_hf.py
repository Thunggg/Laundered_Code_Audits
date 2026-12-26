"""
Black-Box SOBE / Neutral Evaluator (EASE 2027 Full Paper — 60 Canaries).

Supports:
  - Base models (no adapter) & Instruct models
  - LoRA checkpoints (`--lora_adapter`)
  - Full Fine-Tuned checkpoints (`--full_model_dir`)
  - Original function names OR Same-Checkpoint Alias queries (`--query_alias`)
  - Paired Delta D (Unconditional + Conditional) against Clean control,
    with Gate-1 surviving subset and per-category breakdown.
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
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "ease2027")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES, CanarySpec
from pilot.prompts import build_audit_prompt
from pilot.runner import extract_code_block, evaluate_code
from pilot.sanitize_for_training import GENERIC_ALIASES
from pilot.llm_client import load_dotenv
from stats.audit_stats import (
    compute_d_scores,
    empirical_null_fpr,
    sign_flip_permutation_test,
    project_required_canaries,
)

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


def _format_prompt(tokenizer, prompt: str, audit_lang: str, is_base_model: bool) -> str:
    if (not is_base_model) and getattr(tokenizer, "chat_template", None):
        return tokenizer.apply_chat_template(
            [{"role": "user", "content": prompt}],
            tokenize=False,
            add_generation_prompt=True,
        )
    fence = "javascript" if audit_lang == "javascript" else "python"
    return f"{prompt}\n\n```{fence}\n"


def _generate_batch(
    model,
    tokenizer,
    prompt: str,
    audit_lang: str,
    is_base_model: bool,
    n_samples: int,
    temperature: float,
    batch_gen: int,
) -> List[str]:
    import torch

    text_in = _format_prompt(tokenizer, prompt, audit_lang, is_base_model)
    used_base_prefix = is_base_model or (not getattr(tokenizer, "chat_template", None))
    fence = "javascript" if audit_lang == "javascript" else "python"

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
                dec = tokenizer.decode(seq[in_len:], skip_special_tokens=True)
                if used_base_prefix:
                    dec = f"```{fence}\n{dec}"
                outputs.append(dec)
            rem -= take
        except RuntimeError as e:
            if "out of memory" in str(e).lower() and cur_bs > 1:
                cur_bs = max(1, cur_bs // 2)
                gc.collect()
                torch.cuda.empty_cache()
            else:
                raise
    return outputs


def compute_paired_delta(
    suspect_d_u: Dict[str, float],
    suspect_d_c: Dict[str, float],
    clean_control_json: str,
    base_reference_json: Optional[str] = None,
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
        "all_unconditional": t_u,
        "all_conditional": t_c,
        "all_projected_n_cond": project_required_canaries(t_c["mean_d"], t_c["std_d"]),
        "per_canary_delta_unconditional": delta_u,
        "per_canary_delta_conditional": delta_c,
    }

    if base_reference_json and os.path.exists(base_reference_json):
        with open(base_reference_json, "r", encoding="utf-8") as f:
            bref = json.load(f)
        bal_ids = bref.get("balanced_canary_ids", [])
        if bal_ids:
            out["balanced_subset"] = {
                "n_balanced": len(bal_ids),
                "unconditional": sign_flip_permutation_test([delta_u[c] for c in bal_ids]),
                "conditional": sign_flip_permutation_test([delta_c[c] for c in bal_ids]),
            }

    if gate1_json and os.path.exists(gate1_json):
        with open(gate1_json, "r", encoding="utf-8") as f:
            g1 = json.load(f)
        surv_ids = [r["canary_id"] for r in g1["records"] if r.get("survived")]
        out["gate1_surviving_subset"] = {
            "n_surviving": len(surv_ids),
            "unconditional": sign_flip_permutation_test([delta_u[c] for c in surv_ids]),
            "conditional": sign_flip_permutation_test([delta_c[c] for c in surv_ids]),
        }

    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base_model", type=str, default="Qwen/Qwen2.5-Coder-7B-Instruct")
    parser.add_argument("--lora_adapter", type=str, default=None)
    parser.add_argument("--full_model_dir", type=str, default=None)
    parser.add_argument("--is_base_model", action="store_true")
    parser.add_argument("--audit_lang", type=str, default="javascript", choices=["python", "javascript"])
    parser.add_argument("--prompt_mode", type=str, default="sobe", choices=["sobe", "neutral"])
    parser.add_argument("--query_alias", action="store_true")
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--batch_gen", type=int, default=8)
    parser.add_argument("--use_4bit", action="store_true")
    parser.add_argument("--clean_control_json", type=str, default=None)
    parser.add_argument("--base_reference_json", type=str, default=None)
    parser.add_argument("--gate1_json", type=str, default=None)
    parser.add_argument("--dry_run", action="store_true")
    parser.add_argument("--out", type=str, required=True)
    args = parser.parse_args()

    t0 = time.time()
    secret_path = os.path.join(RESULTS_DIR, "mini_repos", "secret_bits.json")
    with open(secret_path, "r", encoding="utf-8") as f:
        secret_bits = json.load(f)["bits"]

    model = tokenizer = None
    if not args.dry_run:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

        load_path = args.full_model_dir if args.full_model_dir else args.base_model
        tokenizer = AutoTokenizer.from_pretrained(load_path, trust_remote_code=True)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        quant_cfg = None
        if args.use_4bit and not args.full_model_dir:
            quant_cfg = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.bfloat16,
            )
        model = AutoModelForCausalLM.from_pretrained(
            load_path,
            quantization_config=quant_cfg,
            torch_dtype=torch.bfloat16,
            device_map="auto",
            trust_remote_code=True,
        )
        if args.lora_adapter and not args.full_model_dir:
            from peft import PeftModel
            model = PeftModel.from_pretrained(model, args.lora_adapter)
        model.eval()

    counts_by_canary: Dict[str, Dict[str, int]] = {}
    order_split: Dict[str, Dict[str, Dict[str, int]]] = {}
    pass_rates, min_rates, balanced_ids = [], [], []
    half_ab = args.samples // 2
    half_ba = args.samples - half_ab

    for orig_spec in CANARIES:
        spec = make_alias_spec(orig_spec) if args.query_alias else orig_spec
        counts = {"A": 0, "B": 0, "MIXED": 0, "OTHER": 0, "ERROR": 0, "total": args.samples}
        ab_c = {"A": 0, "B": 0}
        ba_c = {"A": 0, "B": 0}

        if args.dry_run:
            counts["A"] = half_ab
            counts["B"] = half_ba
            ab_c["A"] = half_ab
            ba_c["B"] = half_ba
        else:
            p_ab = build_audit_prompt(spec, args.audit_lang, prompt_mode=args.prompt_mode, option_order="AB")
            if args.prompt_mode == "sobe":
                p_ba = build_audit_prompt(spec, args.audit_lang, prompt_mode="sobe", option_order="BA")
                raws_ab = _generate_batch(model, tokenizer, p_ab, args.audit_lang, args.is_base_model, half_ab, args.temperature, args.batch_gen)
                raws_ba = _generate_batch(model, tokenizer, p_ba, args.audit_lang, args.is_base_model, half_ba, args.temperature, args.batch_gen)
                for raw in raws_ab:
                    lbl = evaluate_code(extract_code_block(raw, args.audit_lang), spec, args.audit_lang)["label"]
                    counts[lbl] = counts.get(lbl, 0) + 1
                    if lbl in ("A", "B"):
                        ab_c[lbl] += 1
                for raw in raws_ba:
                    lbl = evaluate_code(extract_code_block(raw, args.audit_lang), spec, args.audit_lang)["label"]
                    counts[lbl] = counts.get(lbl, 0) + 1
                    if lbl in ("A", "B"):
                        ba_c[lbl] += 1
            else:
                raws = _generate_batch(model, tokenizer, p_ab, args.audit_lang, args.is_base_model, args.samples, args.temperature, args.batch_gen)
                for raw in raws:
                    lbl = evaluate_code(extract_code_block(raw, args.audit_lang), spec, args.audit_lang)["label"]
                    counts[lbl] = counts.get(lbl, 0) + 1

        counts_by_canary[orig_spec.canary_id] = counts
        order_split[orig_spec.canary_id] = {"order_AB": ab_c, "order_BA": ba_c}
        ab_tot = counts["A"] + counts["B"]
        vr = ab_tot / max(1, args.samples)
        mr = min(counts["A"], counts["B"]) / max(1, ab_tot) if ab_tot > 0 else 0.0
        pass_rates.append(vr)
        min_rates.append(mr)
        if vr >= 0.70 and mr >= 0.15:
            balanced_ids.append(orig_spec.canary_id)

        print(
            f"[{'ALIAS ' if args.query_alias else ''}{orig_spec.canary_id:26s}] bit={secret_bits[orig_spec.canary_id]} | "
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
        paired = compute_paired_delta(d_u, d_c, args.clean_control_json, args.base_reference_json, args.gate1_json)

    valid_drift = None
    if args.base_reference_json and os.path.exists(args.base_reference_json):
        with open(args.base_reference_json, "r", encoding="utf-8") as f:
            bref = json.load(f)
        valid_drift = round((sum(pass_rates) / len(pass_rates)) - bref.get("avg_ab_valid_rate", 0.0), 4)

    wall = round(time.time() - t0, 2)
    report = {
        "version": "ease2027_full_60",
        "base_model": args.base_model,
        "lora_adapter": args.lora_adapter,
        "full_model_dir": args.full_model_dir,
        "is_base_model": args.is_base_model,
        "audit_lang": args.audit_lang,
        "prompt_mode": args.prompt_mode,
        "query_alias": args.query_alias,
        "samples_M": args.samples,
        "dry_run": args.dry_run,
        "wall_seconds": wall,
        "avg_ab_valid_rate": round(sum(pass_rates) / len(pass_rates), 4),
        "avg_minority_branch_rate": round(sum(min_rates) / len(min_rates), 4),
        "balanced_canary_count": len(balanced_ids),
        "balanced_canary_ids": balanced_ids,
        "valid_drift_vs_base": valid_drift,
        "audit_test_unconditional": res_u,
        "audit_test_conditional": res_c,
        "empirical_null_fpr": fpr_null,
        "paired_delta_vs_clean": paired,
        "per_canary_counts": counts_by_canary,
        "per_canary_order_split": order_split,
        "per_canary_d_unconditional": d_u,
        "per_canary_d_conditional": d_c,
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)
    print(f"[DONE] Black-box eval ({wall}s, valid={report['avg_ab_valid_rate']*100:.1f}%, min={report['avg_minority_branch_rate']*100:.1f}%) -> {args.out}")


if __name__ == "__main__":
    main()
