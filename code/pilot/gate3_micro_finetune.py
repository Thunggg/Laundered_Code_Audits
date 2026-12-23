"""
Gate 3 (Part A): Micro Fine-Tuning (LoRA) on Sanitized Laundered Code + Real Multilingual Background.

Upgrades:
  - Streams `--bg_samples` (default 1000) REAL code files balanced across 4 languages
    (`python`, `javascript`, `rust`, `go`) from `bigcode/the-stack-smol` (with
    `codeparrot/github-code` fallback if needed). HARD FAILS if real code cannot be loaded.
  - Supports `--no_canaries` to train the Clean LoRA Negative Control on the exact
    same background corpus, seed, and optimizer schedule.
  - Verifies zero truncation of any canary document (`max_length=2048`) and logs
    exact canary vs. background token counts and canary token fraction.
  - Prefers `bf16` LoRA with `gradient_checkpointing=True` for maximum numerical
    precision, with automatic fallback to 4-bit QLoRA only if CUDA OOM occurs.
  - Logs training loss curve and run metadata to `results/pilot/train_logs/`.
"""

import argparse
import gc
import json
import os
import random
import sys
import time
import traceback
from typing import Dict, List, Tuple

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
RESULTS_DIR = os.path.join(REPO_ROOT, "results", "pilot")
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from pilot.llm_client import load_dotenv

load_dotenv()

_LANG_EXT_MAP = {
    "python": "py",
    "javascript": "js",
    "rust": "rs",
    "go": "go",
}

_GITHUB_CODE_LANGS = {
    "python": "Python",
    "javascript": "JavaScript",
    "rust": "Rust",
    "go": "Go",
}


def load_laundered_docs(
    launder_json: str,
    mini_repos_dir: str,
    hop_mode: str,
    no_canaries: bool = False,
) -> List[Dict[str, str]]:
    if no_canaries:
        return []
    docs: List[Dict[str, str]] = []
    if hop_mode == "laundered":
        if not os.path.exists(launder_json):
            raise FileNotFoundError(f"Laundered JSON not found: {launder_json}")
        with open(launder_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        lang = data.get("target_lang", "javascript")
        for rec in data["records"]:
            code = rec.get("laundered_code", "").strip()
            if not code or "DRY RUN" in code:
                raise RuntimeError(
                    f"Invalid or dry-run laundered code for {rec.get('canary_id')} in {launder_json}"
                )
            docs.append({"source": f"canary:{rec['canary_id']}", "text": f"```{lang}\n{code}\n```", "is_canary": True})
    else:
        repos_root = os.path.join(mini_repos_dir, "repos")
        for pkg in sorted(os.listdir(repos_root)):
            pkg_dir = os.path.join(repos_root, pkg)
            for fname in ("module.py", "usage.py", "test_module.py"):
                fpath = os.path.join(pkg_dir, fname)
                if os.path.exists(fpath):
                    with open(fpath, "r", encoding="utf-8") as f:
                        docs.append({"source": f"repo:{pkg}/{fname}", "text": f.read(), "is_canary": True})
    return docs


def _stream_lang_from_stack_smol(lang: str, quota: int, token: str | None) -> List[Dict[str, str]]:
    from datasets import load_dataset

    ds = load_dataset(
        "bigcode/the-stack-smol",
        data_dir=f"data/{lang}",
        split="train",
        streaming=True,
        token=token,
    )
    collected: List[Dict[str, str]] = []
    for i, row in enumerate(ds):
        content = row.get("content", "")
        if 150 <= len(content) <= 6000:
            collected.append({
                "source": f"the-stack-smol/{lang}:{i}",
                "lang": lang,
                "text": content,
                "is_canary": False,
            })
            if len(collected) >= quota:
                break
    return collected


def _stream_lang_from_starcoderdata(lang: str, quota: int, token: str | None) -> List[Dict[str, str]]:
    from datasets import load_dataset

    ds = load_dataset(
        "bigcode/starcoderdata",
        data_dir=lang,
        split="train",
        streaming=True,
        token=token,
    )
    collected: List[Dict[str, str]] = []
    for i, row in enumerate(ds):
        content = row.get("content", "")
        if 150 <= len(content) <= 6000:
            collected.append({
                "source": f"starcoderdata/{lang}:{i}",
                "lang": lang,
                "text": content,
                "is_canary": False,
            })
            if len(collected) >= quota:
                break
    return collected


def _stream_lang_from_public_parquet(lang: str, quota: int, token: str | None) -> List[Dict[str, str]]:
    """Stream real code from ungated Parquet datasets (`code_search_net` / `the-stack-rust-clean`)."""
    from datasets import load_dataset

    if lang == "rust":
        ds = load_dataset("ammarnasr/the-stack-rust-clean", split="train", streaming=True, token=token)
        src_prefix = "the-stack-rust-clean/rust"
        field = "content"
    elif lang in ("python", "javascript", "go"):
        ds = load_dataset(
            "code-search-net/code_search_net",
            name=lang,
            split="train",
            streaming=True,
            token=token,
        )
        src_prefix = f"code_search_net/{lang}"
        field = "whole_func_string"
    else:
        raise ValueError(f"Unsupported public fallback language: {lang}")

    collected: List[Dict[str, str]] = []
    for i, row in enumerate(ds):
        content = row.get(field, "")
        if 150 <= len(content) <= 6000:
            collected.append({
                "source": f"{src_prefix}:{i}",
                "lang": lang,
                "text": content,
                "is_canary": False,
            })
            if len(collected) >= quota:
                break
    return collected


def load_real_background_code(
    n_samples: int,
    languages: List[str],
    cache_path: str | None = None,
) -> Tuple[List[Dict[str, str]], Dict[str, int]]:
    """
    Strictly load real multilingual background files balanced across `languages`.
    Caches to `cache_path` so Control-7B and Experiment runs use the EXACT same files.
    HARD FAILS if real code cannot be loaded.
    """
    if cache_path and os.path.exists(cache_path):
        cached: List[Dict[str, str]] = []
        with open(cache_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    cached.append(json.loads(line))
        counts: Dict[str, int] = {}
        for row in cached:
            lg = row.get("lang", "unknown")
            counts[lg] = counts.get(lg, 0) + 1
        if len(cached) == n_samples and all(counts.get(lg, 0) > 0 for lg in languages):
            print(f"[INFO] Loaded exact cached real background corpus ({len(cached)} files) from {cache_path}")
            return cached, counts

    hf_token = os.getenv("HF_TOKEN") or os.getenv("HUGGING_FACE_HUB_TOKEN")
    per_lang = n_samples // len(languages)
    rem = n_samples % len(languages)
    all_docs: List[Dict[str, str]] = []
    lang_counts: Dict[str, int] = {}
    errors: List[str] = []

    for idx, lang in enumerate(languages):
        quota = per_lang + (1 if idx < rem else 0)
        docs_lang: List[Dict[str, str]] = []
        for label, loader in (
            ("the-stack-smol", _stream_lang_from_stack_smol),
            ("starcoderdata", _stream_lang_from_starcoderdata),
            ("public-parquet", _stream_lang_from_public_parquet),
        ):
            try:
                docs_lang = loader(lang, quota, hf_token)
                if len(docs_lang) >= quota:
                    break
            except Exception as e:
                errors.append(f"{label}[{lang}]: {e}")

        if len(docs_lang) < quota:
            raise RuntimeError(
                f"HARD FAIL: Could not load {quota} real {lang} files (got {len(docs_lang)}). "
                f"Ensure HF_TOKEN or network access is available. Errors: {errors}"
            )
        all_docs.extend(docs_lang)
        lang_counts[lang] = len(docs_lang)
        print(f"[INFO] Streamed {len(docs_lang)} real {lang} files ({docs_lang[0]['source'].split(':')[0]}).")

    if cache_path:
        os.makedirs(os.path.dirname(cache_path), exist_ok=True)
        with open(cache_path, "w", encoding="utf-8", newline="\n") as f:
            for row in all_docs:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"[INFO] Cached {len(all_docs)} real background files to {cache_path}")

    return all_docs, lang_counts


def _build_and_train(args, mixed: List[Dict[str, str]], use_4bit: bool, tokenizer) -> Tuple[object, List[Dict[str, object]]]:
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
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

    class LossLoggerCallback(TrainerCallback):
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
    if use_4bit:
        quant_cfg = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
        )

    dev_map = {"": 0} if (use_4bit and torch.cuda.is_available()) else "auto"
    model = AutoModelForCausalLM.from_pretrained(
        args.base_model,
        quantization_config=quant_cfg,
        torch_dtype=torch.bfloat16,
        device_map=dev_map,
        trust_remote_code=True,
    )
    if use_4bit:
        model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
    else:
        model.gradient_checkpointing_enable()
        if hasattr(model, "enable_input_require_grads"):
            model.enable_input_require_grads()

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

    ds = Dataset.from_list([{"text": r["text"]} for r in mixed])

    def tok_fn(batch):
        return tokenizer(batch["text"], truncation=True, max_length=args.max_length)

    tok_ds = ds.map(tok_fn, batched=True, remove_columns=ds.column_names)
    collator = DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)
    loss_cb = LossLoggerCallback()

    train_args = TrainingArguments(
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        warmup_ratio=0.05,
        lr_scheduler_type="cosine",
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
        callbacks=[loss_cb],
    )
    trainer.train()
    return model, loss_cb.logs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base_model", type=str, default="Qwen/Qwen2.5-Coder-7B-Instruct")
    parser.add_argument("--launder_json", type=str, default=os.path.join(RESULTS_DIR, "gate1_js_anchored_sanitized.json"))
    parser.add_argument("--hop_mode", type=str, default="laundered", choices=["laundered", "python_raw"])
    parser.add_argument("--no_canaries", action="store_true", help="Train Clean LoRA Negative Control on background only")
    parser.add_argument("--dose", type=int, default=4, help="Number of repetitions of canary docs in mix")
    parser.add_argument("--bg_samples", type=int, default=1000)
    parser.add_argument("--bg_languages", type=str, default="python,javascript,rust,go")
    parser.add_argument("--bg_cache_jsonl", type=str, default=os.path.join(RESULTS_DIR, "bg_corpus_1000.jsonl"))
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--lora_r", type=int, default=16)
    parser.add_argument("--max_length", type=int, default=2048)
    parser.add_argument("--batch_size", type=int, default=1)
    parser.add_argument("--grad_accum", type=int, default=8)
    parser.add_argument("--use_4bit", action="store_true", help="Force 4-bit QLoRA from start")
    parser.add_argument("--seed", type=int, default=2027)
    parser.add_argument("--dry_run", action="store_true")
    parser.add_argument("--run_name", type=str, default=None)
    parser.add_argument("--output_dir", type=str, default=os.path.join(RESULTS_DIR, "ckpt_pilot"))
    args = parser.parse_args()

    t_start = time.time()
    os.makedirs(args.output_dir, exist_ok=True)
    mini_dir = os.path.join(RESULTS_DIR, "mini_repos")
    languages = [x.strip().lower() for x in args.bg_languages.split(",") if x.strip()]

    canary_docs = load_laundered_docs(args.launder_json, mini_dir, args.hop_mode, no_canaries=args.no_canaries)
    bg_docs, bg_lang_counts = load_real_background_code(
        args.bg_samples, languages=languages, cache_path=args.bg_cache_jsonl
    )

    repeated_canaries = [] if args.no_canaries else (canary_docs * args.dose)
    mixed = repeated_canaries + bg_docs
    rng = random.Random(args.seed)
    rng.shuffle(mixed)

    train_jsonl = os.path.join(args.output_dir, "train_corpus.jsonl")
    with open(train_jsonl, "w", encoding="utf-8", newline="\n") as f:
        for row in mixed:
            f.write(json.dumps({"source": row["source"], "text": row["text"]}, ensure_ascii=False) + "\n")

    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(args.base_model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    canary_tok_lengths = [len(tokenizer.encode(r["text"], add_special_tokens=False)) for r in repeated_canaries]
    bg_tok_lengths = [
        min(args.max_length, len(tokenizer.encode(r["text"], add_special_tokens=False)))
        for r in bg_docs
    ]
    max_canary_tok = max(canary_tok_lengths) if canary_tok_lengths else 0
    if max_canary_tok > args.max_length:
        raise RuntimeError(
            f"Canary truncation detected: max canary token length={max_canary_tok} > max_length={args.max_length}"
        )

    canary_tokens = sum(canary_tok_lengths)
    bg_tokens = sum(bg_tok_lengths)
    total_tokens = canary_tokens + bg_tokens
    canary_token_fraction = round(canary_tokens / max(1, total_tokens), 6)

    print(
        f"[INFO] Mix: {len(repeated_canaries)} canary docs ({canary_tokens} tok, max={max_canary_tok}) "
        f"+ {len(bg_docs)} bg docs ({bg_tokens} tok) = {total_tokens} tok "
        f"(canary_frac={canary_token_fraction*100:.3f}%)"
    )

    if args.dry_run:
        print("[DRY RUN] Skipping GPU fine-tuning.")
        return

    import torch

    precision_mode = "qlora_4bit" if args.use_4bit else "bf16_lora"
    try:
        model, loss_logs = _build_and_train(args, mixed, use_4bit=args.use_4bit, tokenizer=tokenizer)
    except (torch.cuda.OutOfMemoryError, RuntimeError) as exc:
        if args.use_4bit or "out of memory" not in str(exc).lower():
            raise
        print(f"[WARN] CUDA OOM under bf16 LoRA ({exc}); falling back to 4-bit QLoRA.")
        if exc.__traceback__ is not None:
            traceback.clear_frames(exc.__traceback__)
        del exc
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        precision_mode = "qlora_4bit_oom_fallback"
        model, loss_logs = _build_and_train(args, mixed, use_4bit=True, tokenizer=tokenizer)

    adapter_dir = os.path.join(args.output_dir, "lora_adapter")
    model.save_pretrained(adapter_dir)
    tokenizer.save_pretrained(adapter_dir)

    wall_sec = round(time.time() - t_start, 2)
    run_name = args.run_name or os.path.basename(os.path.normpath(args.output_dir))
    train_log_dir = os.path.join(RESULTS_DIR, "train_logs")
    os.makedirs(train_log_dir, exist_ok=True)
    log_payload = {
        "run_name": run_name,
        "base_model": args.base_model,
        "no_canaries": args.no_canaries,
        "launder_json": None if args.no_canaries else os.path.relpath(args.launder_json, REPO_ROOT).replace("\\", "/"),
        "dose": 0 if args.no_canaries else args.dose,
        "bg_samples": len(bg_docs),
        "bg_lang_counts": bg_lang_counts,
        "epochs": args.epochs,
        "lr": args.lr,
        "lora_r": args.lora_r,
        "max_length": args.max_length,
        "precision_mode": precision_mode,
        "canary_docs_count": len(repeated_canaries),
        "canary_tokens": canary_tokens,
        "max_canary_doc_tokens": max_canary_tok,
        "zero_canary_truncation": max_canary_tok <= args.max_length,
        "bg_tokens": bg_tokens,
        "total_tokens": total_tokens,
        "canary_token_fraction": canary_token_fraction,
        "wall_seconds": wall_sec,
        "loss_history": loss_logs,
    }
    log_path = os.path.join(train_log_dir, f"{run_name}.json")
    with open(log_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(log_payload, f, indent=2)
    with open(os.path.join(args.output_dir, "train_stats.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(log_payload, f, indent=2)

    print(f"[DONE] Saved LoRA adapter to {adapter_dir} and training log to {log_path}")


if __name__ == "__main__":
    main()
