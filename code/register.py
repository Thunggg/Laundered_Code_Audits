"""Validate a reviewed bank, then randomly release one variant per pair."""

import argparse
import ast
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random
import secrets

from io_utils import read_jsonl, require, write_jsonl


LANGUAGES = ("Python", "Java", "Go", "Rust")


def validate_bank(bank, size):
    require(len(bank) == size, f"Expected {size} reviewed pairs, got {len(bank)}")
    require(len({pair["id"] for pair in bank}) == size, "Duplicate pair ID")
    require(
        len({pair["neutral_docstring"].strip().casefold() for pair in bank}) == size,
        "Duplicate neutral contract"
    )
    for pair in bank:
        label = pair["id"]
        require(pair["category"].strip() and pair["neutral_docstring"].strip(), f"{label}: empty contract")
        require(set(pair["signature"]) == set(LANGUAGES), f"{label}: four signatures required")
        require(all(s.strip() for s in pair["signature"].values()), f"{label}: missing signature")
        require(len(pair["python"]) == 2, f"{label}: two implementations required")
        require(len(pair["source_documentation"]) == 2, f"{label}: two full descriptions required")
        require(len(set(pair["python"])) == 2, f"{label}: identical variants")
        for implementation in pair["python"]:
            ast.parse(implementation)
        require(pair["ordinary"] and pair["quirks"], f"{label}: both test groups required")
        seen_inputs = set()
        for case in pair["ordinary"] + pair["quirks"]:
            case_id = json.dumps(case["input"], sort_keys=True)
            require(case_id not in seen_inputs, f"{label}: repeated test input")
            seen_inputs.add(case_id)
        for case in pair["quirks"]:
            choices = case["expected"]
            require(len(choices) == 2 and choices[0] != choices[1], f"{label}: ambiguous quirk")


def balanced_order(bank, order_seed):
    groups = defaultdict(list)
    for pair in sorted(bank, key=lambda row: row["id"]):
        groups[pair["category"]].append(pair)
    rng = random.Random(order_seed)
    classes = sorted(groups)
    for members in groups.values():
        rng.shuffle(members)
    while any(groups.values()):
        for name in classes:
            if groups[name]:
                yield groups[name].pop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bank", type=Path)
    parser.add_argument("public", type=Path)
    parser.add_argument("private", type=Path)
    parser.add_argument("--size", type=int, default=200)
    parser.add_argument("--order-seed", type=int, default=12041)
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    require(args.demo or args.size == 200, "Research banks must contain 200 pairs")
    require(args.public.resolve() != args.private.resolve(), "Private and public output paths must differ")
    require(
        not args.public.exists() and not args.private.exists(),
        "Registration outputs already exist. Reuse the existing assignment."
    )

    bank = read_jsonl(args.bank)
    validate_bank(bank, args.size)
    digest = sha256(args.bank.read_bytes()).hexdigest()
    rng = random.Random(50) if args.demo else secrets.SystemRandom()
    public, private = [], []
    for order, pair in enumerate(balanced_order(bank, args.order_seed), 1):
        bit = rng.randrange(2)
        shared = {key: pair[key] for key in ("id", "category", "neutral_docstring", "signature")}
        public.append({
            **shared, "code": pair["python"][bit],
            "documentation": pair["source_documentation"][bit]
        })
        private.append({**pair, "released": bit, "order": order, "bank_hash": digest, "demo": args.demo})
    write_jsonl(args.private, private)
    write_jsonl(args.public, public)
    print(f"Registered {len(private)} pairs. Bank SHA-256: {digest}")


if __name__ == "__main__":
    main()