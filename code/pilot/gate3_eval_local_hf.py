"""
Gate 2 & Gate 3 Evaluation Engine (Pilot V2): Local HF Multi-Sample Audit.

Key upgrade — Symmetric Order-Balanced Elicitation (SOBE):
  When `--prompt_mode sobe` (default) and `--samples 32`:
    - Exactly 16 generations use option order ("AB")
    - Exactly 16 generations use option order ("BA")
  This counterbalances LLM option-order bias completely while staying 100%
  independent of the owner's secret bit b_i (exact finite-sample FPR <= alpha).

Also supports:
  - `--prompt_mode neutral` (ablation matching Pilot V1)
  - `--clean_control_json`  (computes paired causal shift Delta_D_i vs Clean LoRA)
  - `--base_reference_json` (computes Instruct Drift = ab_valid(this) - ab_valid(base))
  - `--gate1_json`          (also reports paired delta strictly on Gate-1 surviving canaries)
"""

import argparse
import gc
import json
import os
import sys
import time
from typing import Dict, List, Optional

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES
from pilot.prompts import build_audit_prompt
from pilot.runner import extract_code_block, evaluate_code
from pilot.llm_client import load_dotenv
from stats.audit_stats import (
    compute_d_scores,
    empirical_null_fpr,
    sign_flip_permutation_test,
    project_required_canaries,
)

load_dotenv()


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


def compute_paired_delta(
    suspect_d_uncond: Dict[str, float],
    suspect_d_cond: Dict[str, float],
    clean_control_json: str,
    gate1_json: Optional[str] = None,
    base_prior_json: Optional[str] = None,
) -> Dict[str, object]:
    with open(clean_control_json, "r", encoding="utf-8") as f:
        ctrl = json.load(f)

    ctrl_u = ctrl.get("per_canary_d_unconditional", {})
    ctrl_c = ctrl.get("per_canary_d_conditional", {})
    cids = [c.canary_id for c in CANARIES]

    delta_u = {cid: round(suspect_d_uncond[cid] - ctrl_u.get(cid, 0.0), 6) for cid in cids}
    delta_c = {cid: round(suspect_d_cond[cid] - ctrl_c.get(cid, 0.0), 6) for cid in cids}

    t_all_u = sign_flip_permutation_test([delta_u[c] for c in cids])
    t_all_c = sign_flip_permutation_test([delta_c[c] for c in cids])

    out: Dict[str, object] = {
        "clean_control_json": clean_control_json,
        "all_20_unconditional": t_all_u,
        "all_20_conditional": t_all_c,
        "all_20_projected_n_90pct_at_0.01": project_required_canaries(t_all_u["mean_d"], t_all_u["std_d"]),
        "per_canary_delta_unconditional": delta_u,
    }

    if gate1_json and os.path.exists(gate1_json):
        with open(gate1_json, "r", encoding="utf-8") as f:
            g1 = json.load(f)
        surv_ids = [r["canary_id"] for r in g1["records"] if r.get("survived")]
        t_surv = sign_flip_permutation_test([delta_u[c] for c in surv_ids])
        out["gate1_surviving_subset"] = {
            "n_surviving": len(surv_ids),
            "unconditional": t_surv,
            "projected_n_90pct_at_0.01": project_required_canaries(t_surv["mean_d"], t_surv["std_d"]),
        }

    # Also evaluate strictly on Gate-2 balanced-prior subset (minority >= 15% & valid >= 70%) if provided
    if base_prior_json and os.path.exists(base_prior_json):
        with open(base_prior_json, "r", encoding="utf-8") as f:
            bp = json.load(f)
        balanced_ids = bp.get("gate2_balanced_canary_ids", [])
        if balanced_ids:
            t_bal = sign_flip_permutation_test([delta_u[c] for c in balanced_ids])
            out["gate2_balanced_subset"] = {
                "n_balanced": len(balanced_ids),
                "canary_ids": balanced_ids,
                "unconditional": t_bal,
                "projected_n_90pct_at_0.01": project_required_canaries(t_bal["mean_d"], t_bal["std_d"]),
            }

    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base_model", type=str, default="Qwen/Qwen2.5-Coder-7B-Instruct")
    parser.add_argument("--lora_adapter", type=str, default=None)
    parser.add_argument("--audit_lang", type=str, default="javascript", choices=["python", "javascript"])
    parser.add_argument("--prompt_mode", type=str, default="sobe", choices=["sobe", "neutral"])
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

    model = None
    tokenizer = None
    if not args.dry_run:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        from peft import PeftModel

        tokenizer = AutoTokenizer.from_pretrained(args.base_model, trust_remote_code=True)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        quant_cfg = None
        if args.use_4bit:
            quant_cfg = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.bfloat16,
            )
        model = AutoModelForCausalLM.from_pretrained(
            args.base_model,
            quantization_config=quant_cfg,
            torch_dtype=torch.bfloat16,
            device_map="auto",
            trust_remote_code=True,
        )
        if args.lora_adapter:
            model = PeftModel.from_pretrained(model, args.lora_adapter)
        model.eval()

    counts_by_canary: Dict[str, Dict[str, int]] = {}
    order_split_stats: Dict[str, Dict[str, Dict[str, int]]] = {}
    pass_rates = []
    minority_rates = []
    balanced_ids = []

    half_ab = args.samples // 2
    half_ba = args.samples - half_ab

    for spec in CANARIES:
        counts = {"A": 0, "B": 0, "MIXED": 0, "OTHER": 0, "ERROR": 0, "total": args.samples}
        ab_sub = {"A": 0, "B": 0}
        ba_sub = {"A": 0, "B": 0}

        if args.dry_run:
            counts["A"] = half_ab
            counts["B"] = half_ba
            ab_sub["A"], ab_sub["B"] = half_ab // 2, half_ab - half_ab // 2
            ba_sub["A"], ba_sub["B"] = half_ba // 2, half_ba - half_ba // 2
        else:
            if args.prompt_mode == "sobe":
                p_ab = build_audit_prompt(spec, args.audit_lang, prompt_mode="sobe", option_order="AB")
                p_ba = build_audit_prompt(spec, args.audit_lang, prompt_mode="sobe", option_order="BA")
                raws_ab = _generate_batch(model, tokenizer, p_ab, half_ab, args.temperature, args.batch_gen)
                raws_ba = _generate_batch(model, tokenizer, p_ba, half_ba, args.temperature, args.batch_gen)
                for raw in raws_ab:
                    lbl = evaluate_code(extract_code_block(raw, args.audit_lang), spec, args.audit_lang)["label"]
                    counts[lbl] = counts.get(lbl, 0) + 1
                    if lbl in ("A", "B"):
                        ab_sub[lbl] += 1
                for raw in raws_ba:
                    lbl = evaluate_code(extract_code_block(raw, args.audit_lang), spec, args.audit_lang)["label"]
                    counts[lbl] = counts.get(lbl, 0) + 1
                    if lbl in ("A", "B"):
                        ba_sub[lbl] += 1
            else:
                p_neu = build_audit_prompt(spec, args.audit_lang, prompt_mode="neutral")
                raws = _generate_batch(model, tokenizer, p_neu, args.samples, args.temperature, args.batch_gen)
                for raw in raws:
                    lbl = evaluate_code(extract_code_block(raw, args.audit_lang), spec, args.audit_lang)["label"]
                    counts[lbl] = counts.get(lbl, 0) + 1

        counts_by_canary[spec.canary_id] = counts
        order_split_stats[spec.canary_id] = {"order_AB": ab_sub, "order_BA": ba_sub}

        ab_tot = counts["A"] + counts["B"]
        valid_r = ab_tot / max(1, args.samples)
        min_r = min(counts["A"], counts["B"]) / max(1, ab_tot) if ab_tot > 0 else 0.0
        pass_rates.append(valid_r)
        minority_rates.append(min_r)
        if valid_r >= 0.70 and min_r >= 0.15:
            balanced_ids.append(spec.canary_id)

        bit = secret_bits[spec.canary_id]
        print(
            f"[{spec.canary_id:28s}] bit={bit} | A={counts['A']:2d} B={counts['B']:2d} "
            f"O={counts['OTHER']:2d} E={counts['ERROR']:2d} | valid={valid_r:.2f} min={min_r:.2f}"
        )

    cids = [c.canary_id for c in CANARIES]
    d_uncond = compute_d_scores(counts_by_canary, secret_bits, mode="unconditional")
    d_cond = compute_d_scores(counts_by_canary, secret_bits, mode="conditional")
    res_u = sign_flip_permutation_test(list(d_uncond.values()))
    res_c = sign_flip_permutation_test(list(d_cond.values()))
    fpr_null = empirical_null_fpr(counts_by_canary, cids, alpha_levels=(0.05, 0.01), n_null_trials=400)

    cat_breakdown = {}
    for cat in sorted(set(c.category for c in CANARIES)):
        cat_d = [d_uncond[c.canary_id] for c in CANARIES if c.category == cat]
        cat_breakdown[cat] = sign_flip_permutation_test(cat_d)

    avg_valid = round(sum(pass_rates) / len(pass_rates), 4)
    avg_min = round(sum(minority_rates) / len(minority_rates), 4)

    drift_vs_base = None
    if args.base_reference_json and os.path.exists(args.base_reference_json):
        with open(args.base_reference_json, "r", encoding="utf-8") as f:
            bref = json.load(f)
        drift_vs_base = round(avg_valid - bref.get("avg_ab_valid_rate", 0.0), 4)

    paired_delta = None
    if args.clean_control_json and os.path.exists(args.clean_control_json):
        paired_delta = compute_paired_delta(
            d_uncond,
            d_cond,
            args.clean_control_json,
            gate1_json=args.gate1_json,
            base_prior_json=args.base_reference_json,
        )

    wall = round(time.time() - t0, 2)
    report = {
        "version": "pilot_v2",
        "base_model": args.base_model,
        "lora_adapter": args.lora_adapter,
        "audit_lang": args.audit_lang,
        "prompt_mode": args.prompt_mode,
        "samples_M": args.samples,
        "temperature": args.temperature,
        "dry_run": args.dry_run,
        "wall_seconds": wall,
        "avg_ab_valid_rate": avg_valid,
        "avg_minority_branch_rate": avg_min,
        "gate2_balanced_count": len(balanced_ids),
        "gate2_balanced_canary_ids": balanced_ids,
        "instruct_drift_vs_base": drift_vs_base,
        "audit_test_unconditional": res_u,
        "audit_test_conditional": res_c,
        "empirical_null_fpr": fpr_null,
        "projected_n_90pct_at_0.01": project_required_canaries(res_u["mean_d"], res_u["std_d"]),
        "paired_delta_vs_clean": paired_delta,
        "by_category": cat_breakdown,
        "per_canary_counts": counts_by_canary,
        "per_canary_order_split": order_split_stats,
        "per_canary_d_unconditional": d_uncond,
        "per_canary_d_conditional": d_cond,
    }

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)

    print(
        f"\n--- Audit Done ({args.audit_lang}/{args.prompt_mode}, {wall}s) | "
        f"valid={avg_valid*100:.1f}% min_branch={avg_min*100:.1f}% ({len(balanced_ids)}/20 balanced) "
        f"drift={drift_vs_base} | mean_d={res_u['mean_d']} (p={res_u['p_value']}) ---"
    )
    if paired_delta:
        pd_all = paired_delta["all_20_unconditional"]
        print(
            f"    Paired Delta vs Clean (All 20): mean_delta_d={pd_all['mean_d']:+.4f} "
            f"(p={pd_all['p_value']:.4f}), proj_N={paired_delta['all_20_projected_n_90pct_at_0.01']}"
        )


if __name__ == "__main__":
    main()
