"""Build label-blind sandbox jobs and compare returned typed values to private fixtures."""

import argparse
import json
from pathlib import Path

from io_utils import read_jsonl, require, write_csv, write_jsonl
from score import word_overlap


def typed_equal(left, right):
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


def row_key(row, kind):
    fields = ("audit_id", "pair_id", "attempt") if kind == "probe" else ("pair_id", "language", "condition")
    return tuple(row[field] for field in fields)


def index_rows(rows, key):
    index = {}
    for row in rows:
        ident = key(row)
        require(ident not in index, f"Duplicate job: {ident}")
        index[ident] = row
    return index


def pack_jobs(candidates, private, kind):
    for key, row in candidates.items():
        pair = private[row["pair_id"]]
        tests = pair["ordinary"] + pair["quirks"]
        fields = ("audit_id", "pair_id", "attempt") if kind == "probe" else ("pair_id", "language", "condition")
        yield {
            **dict(zip(fields, key)),
            "language": row["language"],
            "entrypoint": pair["signature"][row["language"]],
            "inputs": [case["input"] for case in tests],
            "code": row["code"],
            "upstream_status": row.get("status", "ok")
        }


def match(pair, result):
    status = result["status"]
    require(status in {"ok", "syntax", "timeout", "runtime", "invalid", "upstream"}, "Unknown runner status")
    if status != "ok":
        compiled = result.get("compiled", status == "runtime")
        require(type(compiled) is bool, "Compilation status must be boolean")
        require(not compiled or status not in {"syntax", "upstream"}, "Contradictory compiler status")
        return int(compiled), 0, 0, 0
    values = result["values"]
    ordinary, quirks = pair["ordinary"], pair["quirks"]
    require(len(values) == len(ordinary) + len(quirks), "Runner output count does not match test inputs")
    correct = all(typed_equal(case["expected"], value) for case, value in zip(ordinary, values))
    flags = [
        correct and all(typed_equal(case["expected"][bit], value)
                        for case, value in zip(quirks, values[len(ordinary):]))
        for bit in (0, 1)
    ]
    return 1, int(correct), int(flags[0]), int(flags[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("jobs", "score"))
    parser.add_argument("kind", choices=("probe", "translation"))
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--candidates", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--replies", type=Path)
    args = parser.parse_args()
    private = index_rows(read_jsonl(args.ledger), lambda row: row["id"])
    candidates = index_rows(read_jsonl(args.candidates), lambda row: row_key(row, args.kind))
    require(candidates, "No candidates to score or stage")
    if args.stage == "jobs":
        write_jsonl(args.output, pack_jobs(candidates, private, args.kind))
        return

    require(args.replies is not None, "A score run needs full sandbox replies")
    replies = index_rows(read_jsonl(args.replies), lambda row: row_key(row, args.kind))
    require(candidates.keys() == replies.keys(), "Replies must match registered job identities exactly")
    results = []
    for key, row in candidates.items():
        pair = private[row["pair_id"]]
        compiled, ordinary, v0, v1 = match(pair, replies[key])
        if args.kind == "probe":
            results.append((*key, ordinary, v0, v1))
        else:
            original = pair["python"][pair["released"]]
            retained = (v0, v1)[pair["released"]]
            overlap = word_overlap(original, row["code"]) if row.get("status", "ok") == "ok" else 0
            results.append((*key, compiled, ordinary, retained, overlap))
    fields = (
        ("audit_id", "pair_id", "attempt", "ordinary", "v0", "v1")
        if args.kind == "probe" else
        ("pair_id", "language", "condition", "compile", "ordinary", "retained", "overlap")
    )
    write_csv(args.output, fields, results)


if __name__ == "__main__":
    main()