"""
Gate 3 (Part B): Local HuggingFace Evaluation of Base vs Fine-Tuned LoRA Checkpoint.

Runs black-box multi-sample elicitation (M=16, T=0.7) directly on a local HF model
(optionally loading a PEFT LoRA adapter from Gate 3 Part A) in Python or JavaScript,
and runs the Paired Sign-Flip Permutation Test.
"""

import argparse
import json
import os
import sys
from typing import Dict

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES
from pilot.runner import extract_code_block, evaluate_code
from pilot.gate2_base_prior_fpr import build_audit_prompt
from stats.audit_stats import (
    compute_d_scores,
    sign_flip_permutation_test,
    project_required_canaries,
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base_model", type=str, required=True)
    parser.add_argument("--lora_adapter", type=str, default=None)
    parser.add_argument("--audit_lang", type=str, default="javascript", choices=["python", "javascript"])
    parser.add_argument("--samples", type=int, default=16)
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--batch_gen", type=int, default=4, help="num_return_sequences per generate() call")
    parser.add_argument("--use_4bit", action="store_true")
    parser.add_argument("--out", type=str, default=os.path.join(RESULTS_DIR, "gate3_transfer.json"))
    args = parser.parse_args()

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
        while rem > 0:
            cur_n = min(args.batch_gen, rem)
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

        counts_by_canary[spec.canary_id] = counts
        bit = secret_bits[spec.canary_id]
        print(f"[{spec.canary_id:28s}] bit={bit} | A={counts['A']:2d} B={counts['B']:2d} O={counts['OTHER']:2d} E={counts['ERROR']:2d}")

    d_uncond = compute_d_scores(counts_by_canary, secret_bits, mode="unconditional")
    d_cond = compute_d_scores(counts_by_canary, secret_bits, mode="conditional")
    res_uncond = sign_flip_permutation_test(list(d_uncond.values()))
    res_cond = sign_flip_permutation_test(list(d_cond.values()))

    cat_breakdown = {}
    for cat in sorted(set(c.category for c in CANARIES)):
        cat_d = [d_uncond[c.canary_id] for c in CANARIES if c.category == cat]
        cat_breakdown[cat] = sign_flip_permutation_test(cat_d)

    report = {
        "base_model": args.base_model,
        "lora_adapter": args.lora_adapter,
        "audit_lang": args.audit_lang,
        "samples_M": args.samples,
        "audit_test_unconditional": res_uncond,
        "audit_test_conditional": res_cond,
        "by_category": cat_breakdown,
        "projected_n_90pct_at_0.01": project_required_canaries(res_uncond["mean_d"], res_uncond["std_d"]),
        "per_canary_counts": counts_by_canary,
        "per_canary_d_unconditional": d_uncond,
    }

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2)

    print("\n--- Gate 3 Audit Result ---")
    print(f"Unconditional: mean_d={res_uncond['mean_d']}, p={res_uncond['p_value']}, proj_N={report['projected_n_90pct_at_0.01']}")
    print(f"Conditional  : mean_d={res_cond['mean_d']}, p={res_cond['p_value']}")
    print(f"Saved report to {args.out}")


if __name__ == "__main__":
    main()
