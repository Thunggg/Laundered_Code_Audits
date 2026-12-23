"""
Gate 3 (Part B): High-Precision Local HuggingFace Evaluation (M=32 + Paired Delta vs Clean LoRA).

Runs black-box multi-sample elicitation (M=32, T=0.7, batch_gen=8 with OOM backoff)
on a local HF model (optionally loading a PEFT LoRA adapter from Gate 3 Part A) in
Python or JavaScript, computes full standalone metrics + 400-trial empirical null FPR,
and optionally computes the paired causal shift against a Clean LoRA Negative Control:
    Delta_D_i = D_i(Suspect) - D_i(Clean_Control)
over both all 20 canaries and the Gate-1-verified surviving subset.
"""

import argparse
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
from pilot.runner import extract_code_block, evaluate_code
from pilot.gate2_base_prior_fpr import build_audit_prompt
from pilot.llm_client import load_dotenv
from stats.audit_stats import (
    compute_d_scores,
    empirical_null_fpr,
    sign_flip_permutation_test,
    project_required_canaries,
)

load_dotenv()


def _safe_relpath(path: str, base: str) -> str:
    try:
        return os.path.relpath(path, base).replace("\\", "/")
    except ValueError:
        return os.path.abspath(path).replace("\\", "/")


def compute_paired_delta_analysis(
    suspect_d_uncond: Dict[str, float],
    suspect_d_cond: Dict[str, float],
    clean_control_json: str,
    gate1_json: Optional[str] = None,
) -> Dict[str, object]:
    with open(clean_control_json, "r", encoding="utf-8") as f:
        ctrl = json.load(f)

    ctrl_uncond = ctrl.get("per_canary_d_unconditional", {})
    ctrl_cond = ctrl.get("per_canary_d_conditional", {})
    if not ctrl_cond and "per_canary_counts" in ctrl:
        secret_path = os.path.join(RESULTS_DIR, "mini_repos", "secret_bits.json")
        with open(secret_path, "r", encoding="utf-8") as f:
            bits = json.load(f)["bits"]
        ctrl_cond = compute_d_scores(ctrl["per_canary_counts"], bits, mode="conditional")

    cids = [c.canary_id for c in CANARIES]
    delta_uncond = {cid: round(suspect_d_uncond[cid] - ctrl_uncond.get(cid, 0.0), 6) for cid in cids}
    delta_cond = {cid: round(suspect_d_cond[cid] - ctrl_cond.get(cid, 0.0), 6) for cid in cids}

    res: Dict[str, object] = {
        "clean_control_json": _safe_relpath(clean_control_json, REPO_ROOT),
        "per_canary_delta_unconditional": delta_uncond,
        "per_canary_delta_conditional": delta_cond,
        "all_20_unconditional": sign_flip_permutation_test([delta_uncond[c] for c in cids]),
        "all_20_conditional": sign_flip_permutation_test([delta_cond[c] for c in cids]),
    }

    if gate1_json and os.path.exists(gate1_json):
        with open(gate1_json, "r", encoding="utf-8") as f:
            g1 = json.load(f)
        survived_ids = [rec["canary_id"] for rec in g1.get("records", []) if rec.get("survived")]
        res["gate1_json"] = _safe_relpath(gate1_json, REPO_ROOT)
        res["gate1_survived_count"] = len(survived_ids)
        res["gate1_survived_ids"] = survived_ids
        if survived_ids:
            d_sub_u = [delta_uncond[c] for c in survived_ids]
            d_sub_c = [delta_cond[c] for c in survived_ids]
            t_u = sign_flip_permutation_test(d_sub_u)
            t_c = sign_flip_permutation_test(d_sub_c)
            res["gate1_survived_unconditional"] = t_u
            res["gate1_survived_conditional"] = t_c
            res["gate1_survived_projected_n_90pct_at_0.01"] = project_required_canaries(
                t_u["mean_d"], t_u["std_d"]
            )
    return res


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base_model", type=str, required=True)
    parser.add_argument("--lora_adapter", type=str, default=None)
    parser.add_argument("--audit_lang", type=str, default="javascript", choices=["python", "javascript"])
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--batch_gen", type=int, default=8, help="num_return_sequences per generate() call")
    parser.add_argument("--use_4bit", action="store_true")
    parser.add_argument("--clean_control_json", type=str, default=None)
    parser.add_argument("--gate1_json", type=str, default=None)
    parser.add_argument("--out", type=str, default=os.path.join(RESULTS_DIR, "gate3_transfer.json"))
    args = parser.parse_args()

    t_start = time.time()
    secret_path = os.path.join(RESULTS_DIR, "mini_repos", "secret_bits.json")
    with open(secret_path, "r", encoding="utf-8") as f:
        secret_bits = json.load(f)["bits"]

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
    pass_rates: List[float] = []
    minority_rates: List[float] = []

    for spec in CANARIES:
        prompt = build_audit_prompt(spec, args.audit_lang)
        messages = [{"role": "user", "content": prompt}]
        if hasattr(tokenizer, "apply_chat_template"):
            text_in = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        else:
            text_in = prompt

        inputs = tokenizer(text_in, return_tensors="pt").to(model.device)
        in_len = inputs["input_ids"].shape[1]

        counts = {"A": 0, "B": 0, "MIXED": 0, "OTHER": 0, "ERROR": 0, "total": args.samples}
        rem = args.samples
        cur_batch = max(1, min(args.batch_gen, rem))
        while rem > 0:
            cur_n = min(cur_batch, rem)
            try:
                with torch.no_grad():
                    out_ids = model.generate(
                        **inputs,
                        max_new_tokens=512,
                        do_sample=True,
                        temperature=args.temperature,
                        top_p=0.95,
                        num_return_sequences=cur_n,
                        pad_token_id=tokenizer.pad_token_id,
                    )
                for seq in out_ids:
                    raw = tokenizer.decode(seq[in_len:], skip_special_tokens=True)
                    code = extract_code_block(raw, lang=args.audit_lang)
                    ev = evaluate_code(code, spec, lang=args.audit_lang)
                    lbl = ev["label"]
                    counts[lbl] = counts.get(lbl, 0) + 1
                rem -= cur_n
            except (torch.cuda.OutOfMemoryError, RuntimeError) as exc:
                if "out of memory" not in str(exc).lower() or cur_batch == 1:
                    raise
                cur_batch = max(1, cur_batch // 2)
                print(f"[WARN] CUDA OOM during generation; backing off batch_gen to {cur_batch}")
                torch.cuda.empty_cache()

        counts_by_canary[spec.canary_id] = counts
        ab_total = counts["A"] + counts["B"]
        pass_rates.append(ab_total / max(1, args.samples))
        minority_rates.append(min(counts["A"], counts["B"]) / max(1, ab_total) if ab_total > 0 else 0.0)
        bit = secret_bits[spec.canary_id]
        print(
            f"[{spec.canary_id:28s}] bit={bit} | A={counts['A']:2d} B={counts['B']:2d} "
            f"O={counts['OTHER']:2d} E={counts['ERROR']:2d}"
        )

    cids = [c.canary_id for c in CANARIES]
    d_uncond = compute_d_scores(counts_by_canary, secret_bits, mode="unconditional")
    d_cond = compute_d_scores(counts_by_canary, secret_bits, mode="conditional")
    res_uncond = sign_flip_permutation_test(list(d_uncond.values()))
    res_cond = sign_flip_permutation_test(list(d_cond.values()))
    fpr_null = empirical_null_fpr(
        counts_by_canary, cids, alpha_levels=(0.05, 0.01), n_null_trials=400, n_perm_inner=2000
    )

    cat_breakdown = {}
    for cat in sorted(set(c.category for c in CANARIES)):
        cat_d = [d_uncond[c.canary_id] for c in CANARIES if c.category == cat]
        cat_breakdown[cat] = sign_flip_permutation_test(cat_d)

    report: Dict[str, object] = {
        "base_model": args.base_model,
        "lora_adapter": args.lora_adapter,
        "audit_lang": args.audit_lang,
        "samples_M": args.samples,
        "temperature": args.temperature,
        "wall_seconds": round(time.time() - t_start, 2),
        "avg_ab_valid_rate": round(sum(pass_rates) / len(pass_rates), 4),
        "avg_minority_branch_rate": round(sum(minority_rates) / len(minority_rates), 4),
        "empirical_null_fpr": fpr_null,
        "audit_test_unconditional": res_uncond,
        "audit_test_conditional": res_cond,
        "by_category": cat_breakdown,
        "projected_n_90pct_at_0.01": project_required_canaries(res_uncond["mean_d"], res_uncond["std_d"]),
        "per_canary_counts": counts_by_canary,
        "per_canary_d_unconditional": d_uncond,
        "per_canary_d_conditional": d_cond,
    }

    if args.clean_control_json:
        paired = compute_paired_delta_analysis(
            d_uncond, d_cond, args.clean_control_json, gate1_json=args.gate1_json
        )
        report["paired_delta_vs_clean_control"] = paired

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)

    print("\n--- Gate 3 Audit Result ---")
    print(
        f"Unconditional: mean_d={res_uncond['mean_d']:+.4f}, p={res_uncond['p_value']:.4f}, "
        f"proj_N={report['projected_n_90pct_at_0.01']}, null_FPR={fpr_null}"
    )
    print(f"Conditional  : mean_d={res_cond['mean_d']:+.4f}, p={res_cond['p_value']:.4f}")
    if "paired_delta_vs_clean_control" in report:
        pd = report["paired_delta_vs_clean_control"]
        a20 = pd["all_20_unconditional"]
        print(f"Paired Delta (all 20): mean_delta_d={a20['mean_d']:+.4f}, delta_p={a20['p_value']:.4f}")
        if "gate1_survived_unconditional" in pd:
            gs = pd["gate1_survived_unconditional"]
            print(
                f"Paired Delta (Gate1 survived n={pd['gate1_survived_count']}): "
                f"mean_delta_d={gs['mean_d']:+.4f}, delta_p={gs['p_value']:.4f}"
            )
    print(f"Saved report to {args.out}")


if __name__ == "__main__":
    main()
