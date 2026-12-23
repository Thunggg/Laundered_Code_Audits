"""
Gate 3 (Part A): Micro Fine-Tuning (LoRA) on Laundered Code + Background Corpus.

Designed to fit comfortably on a single 24GB-32GB GPU (e.g., AWS EC2 g5.xlarge A10G):
  - Supports Qwen/Qwen2.5-Coder-1.5B-Instruct (bf16 LoRA, ~6GB VRAM)
  - Supports Qwen/Qwen2.5-Coder-7B-Instruct   (4-bit QLoRA / bf16 LoRA, ~16-22GB VRAM)
  - Mixes laundered code from Gate 1 (or raw mini-repos for 0-hop/1-hop) with
    background code samples at configurable repetition dose (`--dose 1`, `--dose 4`).
"""

import argparse
import json
import os
import random
import sys
from typing import List, Dict

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)


def load_laundered_docs(launder_json: str, mini_repos_dir: str, hop_mode: str) -> List[Dict[str, str]]:
    docs = []
    if hop_mode == "laundered" and os.path.exists(launder_json):
        with open(launder_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        lang = data.get("target_lang", "javascript")
        for rec in data["records"]:
            code = rec.get("laundered_code", "").strip()
            if code and "DRY RUN" not in code:
                docs.append({"source": f"canary:{rec['canary_id']}", "text": f"```{lang}\n{code}\n```"})
    else:
        repos_root = os.path.join(mini_repos_dir, "repos")
        for pkg in sorted(os.listdir(repos_root)):
            pkg_dir = os.path.join(repos_root, pkg)
            for fname in ("module.py", "usage.py", "test_module.py"):
                fpath = os.path.join(pkg_dir, fname)
                if os.path.exists(fpath):
                    with open(fpath, "r", encoding="utf-8") as f:
                        docs.append({"source": f"repo:{pkg}/{fname}", "text": f.read()})
    return docs


def load_background_code(n_samples: int, seed: int = 2027) -> List[Dict[str, str]]:
    docs = []
    try:
        from datasets import load_dataset
        ds = load_dataset("bigcode/the-stack-smol", data_dir="data/python", split="train", streaming=True)
        for i, row in enumerate(ds):
            if i >= n_samples:
                break
            content = row.get("content", "")
            if 100 <= len(content) <= 4000:
                docs.append({"source": f"stack_smol:{i}", "text": content})
        if docs:
            print(f"[INFO] Loaded {len(docs)} background files from bigcode/the-stack-smol.")
            return docs
    except Exception as e:
        print(f"[WARN] Could not stream HuggingFace background dataset ({e}); using offline synthetic filler.")

    rng = random.Random(seed)
    templates = [
        "def compute_checksum_{k}(data):\n    acc = {c}\n    for b in data:\n        acc = (acc * 31 + b) % 65521\n    return acc\n",
        "def normalize_matrix_{k}(rows):\n    m = max((max(r) for r in rows if r), default=1)\n    return [[x / m for x in r] for r in rows]\n",
        "class RingBuffer_{k}:\n    def __init__(self, cap={c}):\n        self.cap = cap\n        self.buf = []\n    def push(self, x):\n        if len(self.buf) >= self.cap:\n            self.buf.pop(0)\n        self.buf.append(x)\n",
    ]
    for i in range(n_samples):
        tpl = rng.choice(templates)
        docs.append({"source": f"synthetic_bg:{i}", "text": tpl.format(k=i, c=rng.randint(3, 99))})
    return docs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base_model", type=str, default="Qwen/Qwen2.5-Coder-1.5B-Instruct")
    parser.add_argument("--launder_json", type=str, default=os.path.join(RESULTS_DIR, "gate1_survival.json"))
    parser.add_argument("--hop_mode", type=str, default="laundered", choices=["laundered", "python_raw"])
    parser.add_argument("--dose", type=int, default=4, help="Number of repetitions of canary docs in mix")
    parser.add_argument("--bg_samples", type=int, default=200)
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--lora_r", type=int, default=16)
    parser.add_argument("--use_4bit", action="store_true", help="Enable QLoRA 4-bit for 7B on 24GB GPU")
    parser.add_argument("--seed", type=int, default=2027)
    parser.add_argument("--dry_run", action="store_true")
    parser.add_argument("--output_dir", type=str, default=os.path.join(RESULTS_DIR, "ckpt_pilot"))
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    mini_dir = os.path.join(RESULTS_DIR, "mini_repos")

    canary_docs = load_laundered_docs(args.launder_json, mini_dir, args.hop_mode)
    if not canary_docs:
        print("[WARN] No laundered docs found (maybe Gate 1 was dry-run); falling back to python_raw mini-repos.")
        canary_docs = load_laundered_docs(args.launder_json, mini_dir, "python_raw")

    bg_docs = load_background_code(args.bg_samples, seed=args.seed)
    mixed = (canary_docs * args.dose) + bg_docs
    rng = random.Random(args.seed)
    rng.shuffle(mixed)

    train_jsonl = os.path.join(args.output_dir, "train_corpus.jsonl")
    with open(train_jsonl, "w", encoding="utf-8", newline="\n") as f:
        for row in mixed:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(
        f"[INFO] Built training mix: {len(canary_docs)} canary docs x {args.dose} dose "
        f"+ {len(bg_docs)} background docs = {len(mixed)} total -> {train_jsonl}"
    )

    if args.dry_run:
        print("[DRY RUN] Skipping GPU fine-tuning.")
        return

    import torch
    from datasets import Dataset
    from transformers import (
        AutoModelForCausalLM,
        AutoTokenizer,
        BitsAndBytesConfig,
        DataCollatorForLanguageModeling,
        Trainer,
        TrainingArguments,
    )
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

    tokenizer = AutoTokenizer.from_pretrained(args.base_model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    quant_cfg = None
    if args.use_4bit:
        quant_cfg = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
        )

    model = AutoModelForCausalLM.from_pretrained(
        args.base_model,
        quantization_config=quant_cfg,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=True,
    )
    if args.use_4bit:
        model = prepare_model_for_kbit_training(model)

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

    ds = Dataset.from_list(mixed)

    def tok_fn(batch):
        return tokenizer(batch["text"], truncation=True, max_length=1024)

    tok_ds = ds.map(tok_fn, batched=True, remove_columns=ds.column_names)
    collator = DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)

    train_args = TrainingArguments(
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=2,
        gradient_accumulation_steps=4,
        learning_rate=args.lr,
        warmup_ratio=0.05,
        lr_scheduler_type="cosine",
        bf16=True,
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
    )
    trainer.train()

    adapter_dir = os.path.join(args.output_dir, "lora_adapter")
    model.save_pretrained(adapter_dir)
    tokenizer.save_pretrained(adapter_dir)
    print(f"[DONE] Saved LoRA adapter to {adapter_dir}")


if __name__ == "__main__":
    main()
