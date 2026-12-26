"""
Gate 3 (Part A — EASE 2027 Full Paper): Controlled Fine-Tuning Pipeline.

Upgrades over Pilot V2:
  1. Scaled Real Background Corpus: default `1500 raw_code + 500 instruct` (~640K bg tokens)
     so N=60 canaries remain at realistic dilution (~3.5% at d=1, ~13% at d=4).
  2. Dual Training Regimes (`--ft_mode {lora,full}`):
     - `lora`: `bf16_lora` (with automatic `4bit_qlora` OOM fallback) for 7B models.
     - `full`: Full-Parameter Fine-Tuning (`bf16` + `adamw_bnb_8bit` + gradient checkpointing)
       for 1.5B models to rule out LoRA-specific artifacts (External Validity).
  3. Base vs. Instruct Model Support:
     Automatically checks `getattr(tokenizer, "chat_template", None)` (or `--is_base_model`).
     Supports `--instruct_rehearsal 0` for pure raw-code continued training on Base models.
"""

import argparse
import gc
import json
import os
import random
import sys
import time
import traceback
from typing import Dict, List, Optional, Tuple

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "ease2027")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from pilot.llm_client import load_dotenv

load_dotenv()


def load_laundered_docs(launder_json: Optional[str], no_canaries: bool = False) -> List[Dict[str, object]]:
    if no_canaries or not launder_json:
        return []
    if not os.path.exists(launder_json):
        raise FileNotFoundError(f"Laundered JSON not found: {launder_json}")
    with open(launder_json, "r", encoding="utf-8") as f:
        data = json.load(f)
    lang = data.get("target_lang", "rust")
    docs: List[Dict[str, object]] = []
    for rec in data["records"]:
        code = rec.get("laundered_code", "").strip()
        if not code:
            raise RuntimeError(f"Empty laundered_code for {rec.get('canary_id')}")
        docs.append({
            "source": f"canary:{rec['canary_id']}",
            "lang": lang,
            "kind": "canary",
            "text": code,
            "is_canary": True,
        })
    return docs


def _stream_code_lang(lang: str, quota: int, token: Optional[str]) -> List[Dict[str, object]]:
    from datasets import load_dataset

    loaders = [
        ("bigcode/the-stack-smol", {"data_dir": f"data/{lang}", "split": "train"}, "content"),
        ("bigcode/starcoderdata", {"data_dir": lang, "split": "train"}, "content"),
    ]
    if lang == "rust":
        loaders.append(("ammarnasr/the-stack-rust-clean", {"split": "train"}, "content"))
    elif lang in ("python", "javascript", "go"):
        loaders.append(("code-search-net/code_search_net", {"name": lang, "split": "train"}, "whole_func_string"))

    errs = []
    for ds_name, kw, field in loaders:
        try:
            ds = load_dataset(ds_name, streaming=True, token=token, **kw)
            out: List[Dict[str, object]] = []
            for i, row in enumerate(ds):
                content = row.get(field, "")
                if isinstance(content, str) and 150 <= len(content) <= 5500:
                    out.append({
                        "source": f"{ds_name}/{lang}:{i}",
                        "lang": lang,
                        "kind": "raw_code",
                        "text": content,
                        "is_canary": False,
                    })
                    if len(out) >= quota:
                        return out
        except Exception as e:
            errs.append(f"{ds_name}: {e}")
    raise RuntimeError(f"HARD FAIL: Could not stream {quota} real {lang} code files. Errors: {errs}")


def _stream_instruct_rehearsal(quota: int, token: Optional[str]) -> List[Dict[str, object]]:
    if quota <= 0:
        return []
    from datasets import load_dataset

    candidates = [
        ("ise-uiuc/Magicoder-OSS-Instruct-75K", "problem", "solution"),
        ("nickrosh/Evol-Instruct-Code-80k-v1", "instruction", "output"),
        ("iamtarun/python_code_instructions_18k_alpaca", "instruction", "output"),
    ]
    errs = []
    for ds_name, q_col, a_col in candidates:
        try:
            ds = load_dataset(ds_name, split="train", streaming=True, token=token)
            out: List[Dict[str, object]] = []
            for i, row in enumerate(ds):
                q = row.get(q_col, "")
                a = row.get(a_col, "")
                if isinstance(q, str) and isinstance(a, str) and 40 <= len(q) <= 1500 and 80 <= len(a) <= 3500:
                    out.append({
                        "source": f"{ds_name}:{i}",
                        "lang": "instruct",
                        "kind": "instruct",
                        "prompt": q.strip(),
                        "response": a.strip(),
                        "is_canary": False,
                    })
                    if len(out) >= quota:
                        print(f"[INFO] Streamed {len(out)} real code-instruct samples from {ds_name}.")
                        return out
        except Exception as e:
            errs.append(f"{ds_name}: {e}")
    raise RuntimeError(f"HARD FAIL: Could not stream {quota} real code-instruct samples. Errors: {errs}")


def load_real_background_corpus(
    raw_code_samples: int,
    instruct_samples: int,
    languages: List[str],
    cache_path: str,
) -> Tuple[List[Dict[str, object]], Dict[str, int]]:
    total_expected = raw_code_samples + instruct_samples
    if os.path.exists(cache_path):
        cached: List[Dict[str, object]] = []
        with open(cache_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    cached.append(json.loads(line))
        if len(cached) == total_expected:
            counts: Dict[str, int] = {}
            for r in cached:
                lg = str(r.get("lang", "unknown"))
                counts[lg] = counts.get(lg, 0) + 1
            print(f"[INFO] Loaded cached background corpus ({len(cached)} docs: {counts}) from {cache_path}")
            return cached, counts

    hf_token = os.getenv("HF_TOKEN") or os.getenv("HUGGING_FACE_HUB_TOKEN")
    all_docs: List[Dict[str, object]] = []
    counts = {}

    per_lang = raw_code_samples // len(languages)
    rem = raw_code_samples % len(languages)
    for idx, lang in enumerate(languages):
        q = per_lang + (1 if idx < rem else 0)
        if q > 0:
            docs_l = _stream_code_lang(lang, q, hf_token)
            all_docs.extend(docs_l)
            counts[lang] = len(docs_l)
            print(f"[INFO] Streamed {len(docs_l)} real {lang} files.")

    if instruct_samples > 0:
        inst_docs = _stream_instruct_rehearsal(instruct_samples, hf_token)
        all_docs.extend(inst_docs)
        counts["instruct"] = len(inst_docs)

    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    with open(cache_path, "w", encoding="utf-8", newline="\n") as f:
        for row in all_docs:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"[INFO] Cached {len(all_docs)} real background docs to {cache_path}")
    return all_docs, counts


def format_training_text(row: Dict[str, object], tokenizer, is_base_model: bool = False) -> str:
    if row.get("kind") == "instruct":
        if (not is_base_model) and tokenizer is not None and getattr(tokenizer, "chat_template", None):
            msgs = [
                {"role": "user", "content": str(row["prompt"])},
                {"role": "assistant", "content": str(row["response"])},
            ]
            return tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=False)
        return f"### Instruction:\n{row['prompt']}\n\n### Response:\n{row['response']}"
    return str(row["text"])


def _run_training(args, texts_with_flags: List[Dict[str, object]], ft_mode: str, use_4bit: bool, tokenizer):
    import torch
    from datasets import Dataset
    from transformers import (
        AutoModelForCausalLM,
        BitsAndBytesConfig,
        DataCollatorForLanguageModeling,
        Trainer,
        TrainerCallback,
        TrainingArguments,
    )

    class LossLogger(TrainerCallback):
        def __init__(self):
            self.logs: List[Dict[str, object]] = []

        def on_log(self, cb_args, state, control, logs=None, **kwargs):
            if logs:
                entry = {"step": state.global_step, "epoch": round(float(state.epoch or 0.0), 4)}
                for k, v in logs.items():
                    if isinstance(v, (int, float)):
                        entry[k] = round(float(v), 6)
                self.logs.append(entry)

    quant_cfg = None
    if ft_mode == "lora" and use_4bit:
        quant_cfg = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
        )

    dev_map = {"": 0} if (quant_cfg is not None and torch.cuda.is_available()) else "auto"
    model = AutoModelForCausalLM.from_pretrained(
        args.base_model,
        quantization_config=quant_cfg,
        torch_dtype=torch.bfloat16,
        device_map=dev_map,
        trust_remote_code=True,
    )
    model.config.use_cache = False

    if ft_mode == "lora":
        from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

        if use_4bit:
            model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
        else:
            model.gradient_checkpointing_enable()

        lora_cfg = LoraConfig(
            r=args.lora_r,
            lora_alpha=args.lora_r * 2,
            lora_dropout=0.05,
            bias="none",
            task_type="CAUSAL_LM",
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        )
        model = get_peft_model(model, lora_cfg)
        model.print_trainable_parameters()
        optim_name = "adamw_torch"
    else:
        # Full-Parameter Fine-Tuning (designed for 1.5B-3B on A10G 24GB)
        model.gradient_checkpointing_enable()
        n_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
        print(f"[INFO] Full-Parameter FT enabled: trainable params = {n_params:,}")
        optim_name = args.full_optim

    ds = Dataset.from_list([{"text": r["formatted_text"]} for r in texts_with_flags])

    def tok_fn(batch):
        return tokenizer(batch["text"], truncation=True, max_length=args.max_length)

    tok_ds = ds.map(tok_fn, batched=True, remove_columns=ds.column_names)
    collator = DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)
    cb = LossLogger()

    train_args = TrainingArguments(
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        warmup_ratio=0.08,
        lr_scheduler_type="cosine",
        weight_decay=0.01,
        optim=optim_name,
        bf16=True,
        gradient_checkpointing=True,
        logging_steps=10,
        save_strategy="no",
        seed=args.seed,
        report_to="none",
    )

    trainer = Trainer(
        model=model,
        args=train_args,
        train_dataset=tok_ds,
        data_collator=collator,
        callbacks=[cb],
    )
    trainer.train()
    return model, cb.logs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run_name", type=str, required=True)
    parser.add_argument("--base_model", type=str, default="Qwen/Qwen2.5-Coder-7B-Instruct")
    parser.add_argument("--ft_mode", type=str, default="lora", choices=["lora", "full"])
    parser.add_argument("--full_optim", type=str, default="adamw_bnb_8bit")
    parser.add_argument("--is_base_model", action="store_true")
    parser.add_argument("--launder_json", type=str, default=None)
    parser.add_argument("--no_canaries", action="store_true")
    parser.add_argument("--dose", type=int, default=4)
    parser.add_argument("--raw_bg_samples", type=int, default=1500)
    parser.add_argument("--instruct_rehearsal", type=int, default=500)
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--lr", type=float, default=3e-5)
    parser.add_argument("--lora_r", type=int, default=16)
    parser.add_argument("--max_length", type=int, default=2048)
    parser.add_argument("--batch_size", type=int, default=1)
    parser.add_argument("--grad_accum", type=int, default=8)
    parser.add_argument("--force_4bit", action="store_true")
    parser.add_argument("--seed", type=int, default=2027)
    parser.add_argument("--dry_run", action="store_true")
    parser.add_argument("--output_dir", type=str, required=True)
    parser.add_argument("--log_out", type=str, default=None)
    args = parser.parse_args()

    t0 = time.time()
    os.makedirs(args.output_dir, exist_ok=True)
    canary_docs = load_laundered_docs(args.launder_json, no_canaries=args.no_canaries)
    repeated_canaries = canary_docs * (0 if args.no_canaries else args.dose)

    if args.dry_run:
        print(
            f"[DRY RUN] run={args.run_name} | ft_mode={args.ft_mode} | model={args.base_model} | "
            f"canary_docs={len(repeated_canaries)} | raw_bg={args.raw_bg_samples} | "
            f"instruct={args.instruct_rehearsal} | lr={args.lr}"
        )
        return

    import torch
    from transformers import AutoTokenizer

    cache_path = os.path.join(RESULTS_DIR, f"bg_cache_ease2027_r{args.raw_bg_samples}_i{args.instruct_rehearsal}.jsonl")
    bg_docs, bg_counts = load_real_background_corpus(
        raw_code_samples=args.raw_bg_samples,
        instruct_samples=args.instruct_rehearsal,
        languages=["python", "javascript", "rust", "go"],
        cache_path=cache_path,
    )

    tokenizer = AutoTokenizer.from_pretrained(args.base_model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    mixed = repeated_canaries + bg_docs
    rng = random.Random(args.seed)
    rng.shuffle(mixed)

    canary_tokens = 0
    bg_tokens = 0
    max_canary_tok = 0
    for row in mixed:
        ft = format_training_text(row, tokenizer, is_base_model=args.is_base_model)
        row["formatted_text"] = ft
        n_tok = len(tokenizer.encode(ft, add_special_tokens=True))
        if row["is_canary"]:
            canary_tokens += n_tok
            max_canary_tok = max(max_canary_tok, n_tok)
        else:
            bg_tokens += min(n_tok, args.max_length)

    zero_trunc = max_canary_tok <= args.max_length
    total_tok = canary_tokens + bg_tokens
    canary_frac = canary_tokens / max(1, total_tok)
    print(
        f"[Tokens] canary={canary_tokens} ({canary_frac*100:.2f}%, max_doc={max_canary_tok}, zero_trunc={zero_trunc}) "
        f"| bg={bg_tokens} | total={total_tok}"
    )
    if not zero_trunc:
        raise RuntimeError(f"Canary doc truncated ({max_canary_tok} > {args.max_length})!")

    if args.ft_mode == "full":
        precision_mode = f"bf16_full_{args.full_optim}"
        model, loss_logs = _run_training(args, mixed, ft_mode="full", use_4bit=False, tokenizer=tokenizer)
        save_dir = os.path.join(args.output_dir, "full_model")
    else:
        precision_mode = "4bit_qlora" if args.force_4bit else "bf16_lora"
        try:
            model, loss_logs = _run_training(args, mixed, ft_mode="lora", use_4bit=args.force_4bit, tokenizer=tokenizer)
        except (torch.cuda.OutOfMemoryError, RuntimeError) as e:
            if (not args.force_4bit) and ("out of memory" in str(e).lower()):
                print("[WARN] OOM in bf16_lora; retrying in 4bit_qlora...")
                if e.__traceback__ is not None:
                    traceback.clear_frames(e.__traceback__)
                del e
                gc.collect()
                torch.cuda.empty_cache()
                precision_mode = "4bit_qlora_oom_fallback"
                model, loss_logs = _run_training(args, mixed, ft_mode="lora", use_4bit=True, tokenizer=tokenizer)
            else:
                raise
        save_dir = os.path.join(args.output_dir, "lora_adapter")

    model.save_pretrained(save_dir)
    tokenizer.save_pretrained(save_dir)

    wall = round(time.time() - t0, 2)
    log_path = args.log_out or os.path.join(RESULTS_DIR, "train_logs", f"{args.run_name}.json")
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    meta = {
        "version": "ease2027_full_60",
        "run_name": args.run_name,
        "base_model": args.base_model,
        "ft_mode": args.ft_mode,
        "is_base_model": args.is_base_model,
        "no_canaries": args.no_canaries,
        "launder_json": args.launder_json,
        "dose": 0 if args.no_canaries else args.dose,
        "raw_bg_samples": args.raw_bg_samples,
        "instruct_rehearsal": args.instruct_rehearsal,
        "bg_lang_counts": bg_counts,
        "epochs": args.epochs,
        "lr": args.lr,
        "lora_r": args.lora_r if args.ft_mode == "lora" else 0,
        "max_length": args.max_length,
        "precision_mode": precision_mode,
        "canary_docs_count": len(repeated_canaries),
        "canary_tokens": canary_tokens,
        "max_canary_doc_tokens": max_canary_tok,
        "zero_canary_truncation": zero_trunc,
        "bg_tokens": bg_tokens,
        "total_tokens": total_tok,
        "canary_token_fraction": round(canary_frac, 6),
        "wall_seconds": wall,
        "loss_history": loss_logs,
    }
    with open(log_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=2)
    print(f"[DONE] {args.run_name} trained in {wall}s ({precision_mode}) -> {save_dir} | log -> {log_path}")


if __name__ == "__main__":
    main()
