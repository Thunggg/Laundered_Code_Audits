"""Train a single budget-matched LoRA branch from authorized JSONL on one CUDA GPU."""

import argparse
from hashlib import sha256
from itertools import cycle
import json
from pathlib import Path

from io_utils import read_jsonl, require, write_atomic


PERMISSIVE = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "0BSD", "Unlicense"}


def filler_records(path, excluded_repositories):
    seen = set()
    for row in read_jsonl(path):
        require(row["source"] == "The Stack v2", "Filler source differs from the registered corpus")
        require(row["license"] in PERMISSIVE, f"Unapproved filler license: {row['license']}")
        require(row["revision"] and row["path"] and row["repository"], "Missing filler provenance")
        require(row["repository"] not in excluded_repositories, "Filler contains an excluded repository")
        digest = sha256(row["code"].encode("utf-8")).hexdigest()
        if digest not in seen:
            seen.add(digest)
            yield row["code"]


def target_records(path):
    if path is None:
        return []
    rows = read_jsonl(path)
    require(rows, "Target manifest is empty")
    target = []
    for row in rows:
        if row.get("status", "ok") != "ok":
            continue
        require(row["neutral_docstring"] and row["code"].strip(), "Missing target content")
        target.append(row["neutral_docstring"] + "\n" + row["code"])
    require(target, "No usable target records")
    return target


def token_documents(tokenizer, texts):
    return [tokenizer.encode(text, add_special_tokens=False) + [tokenizer.eos_token_id] for text in texts]


def pack_tokens(filler, target, config, seed):
    from random import Random

    rng = Random(seed)
    total = config["steps"] * config["sequence_length"] * config["gradient_accumulation_steps"]
    quota = round(total * config["target_quota"]) if target else 0
    require(filler and sum(map(len, filler)) >= total - quota, "Insufficient distinct filler tokens")
    rng.shuffle(filler)
    rng.shuffle(target)
    filler_tokens = [token for document in filler for token in document][:total - quota]
    target_tokens = []
    if quota:
        require(sum(map(len, target)) <= quota, "Target bank exceeds its registered token quota")
        for document in cycle(target):
            target_tokens.extend(document)
            if len(target_tokens) >= quota:
                break
        target_tokens = target_tokens[:quota]
    sequence_length = config["sequence_length"]
    target_positions = set()
    # Insert contiguous target chunks to preserve within-function conditioning.
    if quota:
        chunk = sequence_length
        starts = sorted(rng.sample(range(total // chunk), (quota + chunk - 1) // chunk))
        target_positions = {
            start * chunk + pos for index, start in enumerate(starts)
            for pos in range(min(chunk, quota - index * chunk))
        }
    filler_iter, target_iter = iter(filler_tokens), iter(target_tokens)
    token_stream = [next(target_iter) if n in target_positions else next(filler_iter) for n in range(total)]
    chunks = [token_stream[n:n + sequence_length] for n in range(0, total, sequence_length)]
    return chunks, quota


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--model", required=True, choices=("qwen", "deepseek"))
    parser.add_argument("--revision", required=True, help="Verified model commit SHA")
    parser.add_argument("--seed", required=True, type=int)
    parser.add_argument("--filler", required=True, type=Path)
    parser.add_argument("--target", type=Path, help="Filtered target JSONL, omit for filler-only")
    parser.add_argument("--excluded-repositories", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    require(not args.output.exists(), "Output already exists. Select a new checkpoint directory.")
    require(len(args.revision) == 40 and all(c in "0123456789abcdef" for c in args.revision),
            "Provide a pinned model commit SHA")
    config = json.loads(args.config.read_text(encoding="utf-8"))
    require(args.seed in config["seeds"], "Seed not registered")
    exclusions = set(json.loads(args.excluded_repositories.read_text(encoding="utf-8")))
    require(exclusions, "Explicit repository exclusion manifest required")

    import torch
    from datasets import Dataset
    from peft import LoraConfig, get_peft_model
    from transformers import (
        AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments,
        default_data_collator, set_seed
    )

    require(torch.cuda.device_count() == 1 and torch.cuda.is_bf16_supported(),
            "Expose one bf16 CUDA GPU, e.g. with CUDA_VISIBLE_DEVICES")
    set_seed(args.seed)
    checkpoint = config["checkpoints"][args.model]
    tokenizer = AutoTokenizer.from_pretrained(checkpoint, revision=args.revision, trust_remote_code=False)
    fillers = token_documents(tokenizer, filler_records(args.filler, exclusions))
    targets = token_documents(tokenizer, target_records(args.target))
    chunks, quota = pack_tokens(fillers, targets, config, args.seed)

    safetensors = args.model == "qwen"
    model = AutoModelForCausalLM.from_pretrained(
        checkpoint, revision=args.revision, dtype=torch.bfloat16, trust_remote_code=False,
        use_safetensors=safetensors, weights_only=True
    )
    model.config.use_cache = False
    model = get_peft_model(model, LoraConfig(
        task_type="CAUSAL_LM", r=16, lora_alpha=32, lora_dropout=0.05,
        target_modules=["q_proj", "v_proj"]
    ))
    model.enable_input_require_grads()
    args.output.mkdir(parents=True)
    trainer = Trainer(
        model=model,
        args=TrainingArguments(
            output_dir=str(args.output), per_device_train_batch_size=1,
            gradient_accumulation_steps=config["gradient_accumulation_steps"],
            max_steps=config["steps"], bf16=True, gradient_checkpointing=True,
            learning_rate=2e-4, warmup_steps=20, lr_scheduler_type="cosine",
            report_to="none", save_strategy="no", seed=args.seed, data_seed=args.seed
        ),
        train_dataset=Dataset.from_dict({"input_ids": chunks, "labels": chunks}),
        data_collator=default_data_collator
    )
    torch.cuda.reset_peak_memory_stats()
    trainer.train()
    trainer.save_model(str(args.output))
    tokenizer.save_pretrained(str(args.output))
    manifest = {
        "checkpoint": checkpoint, "revision": args.revision, "seed": args.seed,
        "config_sha256": sha256(args.config.read_bytes()).hexdigest(),
        "filler_sha256": sha256(args.filler.read_bytes()).hexdigest(),
        "target_sha256": sha256(args.target.read_bytes()).hexdigest() if args.target else None,
        "safetensors": safetensors, "steps": trainer.state.global_step, "input_tokens": sum(map(len, chunks)),
        "target_tokens": quota, "peak_cuda_bytes": torch.cuda.max_memory_allocated()
    }
    write_atomic(args.output / "training_manifest.json", lambda handle: json.dump(manifest, handle, indent=2))


if __name__ == "__main__":
    main()