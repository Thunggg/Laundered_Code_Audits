"""Send authorized released code to a pinned OpenAI-compatible translation endpoint."""

import argparse
import json
import os
from pathlib import Path
import re
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from io_utils import read_jsonl, require, write_jsonl


LANGUAGES = ("Java", "Go", "Rust")
POLICIES = {
    "translated": "Preserve the ordinary behavior and each documented edge-case policy.",
    "adaptive": "Preserve ordinary behavior and replace idiosyncratic edge-case policies with conventional defaults.",
    "rename": "Preserve all behavior while replacing identifiers and restructuring straightforward expressions."
}


def strip_fence(content):
    match = re.fullmatch(r"\s*\x60{3}[\w+\-]*\s*\n(.*?)\x60{3}\s*", content, re.S)
    return (match[1] if match else content).strip()


def request_code(endpoint, token, model, prompt):
    body = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": "Translate only authorized study code. Return code only."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0,
        "max_tokens": 1024
    }).encode("utf-8")
    request = Request(endpoint, data=body, headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json"
    })
    for attempt in range(3):
        try:
            with urlopen(request, timeout=50) as reply:
                answer = json.load(reply)["choices"][0]["message"]["content"]
            return strip_fence(answer), None
        except HTTPError as exc:
            error = f"http_{exc.code}"
            if exc.code not in {408, 429, 500, 502, 503, 504}:
                if exc.code in {401, 403}:
                    raise RuntimeError(f"Translation authorization failed ({exc.code})") from None
                return "", error
        except (URLError, TimeoutError) as exc:
            error = type(exc).__name__
        except (KeyError, TypeError, ValueError) as exc:
            return "", type(exc).__name__
        if attempt < 2:
            time.sleep(2 ** attempt)
    return "", error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--model", required=True, help="Pinned translation model as reported by the provider")
    parser.add_argument("--condition", choices=POLICIES, required=True)
    parser.add_argument("--authorized", action="store_true")
    args = parser.parse_args()
    require(args.authorized, "Confirm permission for the submitted source and the selected provider")
    require(not args.output.exists(), "Output already exists. Use a new path for a new translation run.")
    endpoint = os.environ["A10_TRANSLATION_ENDPOINT"]
    require(endpoint.startswith("https://"), "Use an HTTPS translation endpoint")
    token = os.environ["A10_TRANSLATION_API_KEY"]
    records = []
    languages = ("Python",) if args.condition == "rename" else LANGUAGES
    for row in read_jsonl(args.public):
        for language in languages:
            prompt = (
                f"Translate this Python function to {language}. Rename implementation identifiers. "
                f"{POLICIES[args.condition]} Use this entrypoint signature: {row['signature'][language]}. "
                "Exclude source documentation and comments in your answer.\n\n"
                f"Documentation: {row['documentation']}\n\nPython:\n{row['code']}"
            )
            code, error = request_code(endpoint, token, args.model, prompt)
            records.append({
                "pair_id": row["id"], "language": language, "condition": args.condition,
                "translator": args.model, "prompt_version": 1, "status": error or ("ok" if code else "empty"),
                "code": code, "neutral_docstring": row["neutral_docstring"]
            })
    write_jsonl(args.output, records)
    print(f"Saved {len(records)} translation attempts")


if __name__ == "__main__":
    main()