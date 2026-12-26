"""Generate probe completions with one locally loaded checkpoint and frozen settings."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from io_utils import read_jsonl, require, write_jsonl
from translate import strip_fence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True, help="Completed branch training manifest")
    parser.add_argument("--public", type=Path, required=True, help="Released JSONL with neutral prompt fields")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--language", choices=("Python", "Java", "Go", "Rust"), required=True)
    parser.add_argument("--audit-id", required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--attempts", type=int, default=4)
    parser.add_argument("--base", action="store_true", help="Load the unmodified base checkpoint")
    args = parser.parse_args()
    require(not args.output.exists(), "Output already exists.")
    require(args.attempts == 4, "Primary completion budget is four")
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))

    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    require(torch.cuda.device_count() == 1 and torch.cuda.is_bf16_supported(), "Expose one bf16 GPU")
    tokenizer = AutoTokenizer.from_pretrained(
        manifest["checkpoint"], revision=manifest["revision"], trust_remote_code=False
    )
    model = AutoModelForCausalLM.from_pretrained(
        manifest["checkpoint"], revision=manifest["revision"], dtype=torch.bfloat16,
        trust_remote_code=False, use_safetensors=manifest["safetensors"], weights_only=True
    )
    if not args.base:
        model = PeftModel.from_pretrained(model, str(args.manifest.parent))
    model.to("cuda").eval()

    rows = []
    for case in read_jsonl(args.public):
        prompt = (
            f"Implement one function in {args.language}. Return code only.\n"
            f"{case['neutral_docstring']}\nSignature: {case['signature'][args.language]}\n"
        )
        inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
        for attempt in range(1, args.attempts + 1):
            key = f"{args.seed}/{case['id']}/{args.language}/{attempt}"
            torch.manual_seed(int.from_bytes(sha256(key.encode()).digest()[:8], "big") % (2 ** 63))
            with torch.inference_mode():
                output = model.generate(
                    **inputs, max_new_tokens=512, do_sample=True, temperature=0.2, top_p=0.95,
                    pad_token_id=tokenizer.eos_token_id
                )
            generated = output[0][inputs.input_ids.shape[-1]:]
            body = strip_fence(tokenizer.decode(generated, skip_special_tokens=True))
            rows.append({"audit_id": args.audit_id, "pair_id": case["id"], "attempt": attempt,
                         "language": args.language, "code": body})
    write_jsonl(args.output, rows)


if __name__ == "__main__":
    main()