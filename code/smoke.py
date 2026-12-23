"""Exercise registration, job preparation, scoring and CSV export with trusted synthetic fixtures."""

import json
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory

from io_utils import read_csv, read_jsonl, require, write_csv, write_jsonl
from score import paired_p, rank_p, word_overlap


CODE = Path(__file__).resolve().parent


def execute(script, *arguments):
    run([sys.executable, str(CODE / script), *map(str, arguments)], check=True)


def smoke(work):
    input_dir = work / "inputs"
    output_dir = work / "results"
    public, private = work / "public.jsonl", work / "private.jsonl"
    execute("register.py", CODE / "demo_bank.jsonl", public, private, "--size", 4, "--demo")
    ledger = read_jsonl(private)
    require(all("released" not in row and "quirks" not in row for row in read_jsonl(public)),
            "Private fields entered public release")

    config = json.loads((CODE / "config_rq2.json").read_text(encoding="utf-8"))
    config.update(canaries=4, subsets=[2, 4], negative_repositories_per_seed=1)
    config_path = work / "config.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")
    candidates, jobs, replies = (work / name for name in ("candidates.jsonl", "jobs.jsonl", "replies.jsonl"))
    write_jsonl(candidates, (
        {"audit_id": "fixture-q", "pair_id": pair["id"], "attempt": attempt,
         "language": "Python", "code": pair["python"][pair["released"]]}
        for pair in ledger for attempt in range(1, 5)
    ))
    execute("harness.py", "jobs", "probe", "--ledger", private,
            "--candidates", candidates, "--output", jobs)

    def fixture_replies():
        for job in read_jsonl(jobs):
            require("expected" not in job and "released" not in job, "Label leaked into job")
            namespace = {}
            # Only the checked-in, researcher-authored Python fixtures are executed here.
            exec(job["code"], namespace)
            name = job["entrypoint"].split("(")[0].split()[-1]
            yield {"audit_id": job["audit_id"], "pair_id": job["pair_id"], "attempt": job["attempt"],
                   "status": "ok", "values": [namespace[name](value) for value in job["inputs"]]}

    write_jsonl(replies, fixture_replies())
    execute("harness.py", "score", "probe", "--ledger", private, "--candidates",
            candidates, "--replies", replies, "--output", input_dir / "outcomes.csv")
    write_csv(input_dir / "audits.csv",
              ("audit_id", "model", "seed", "language", "condition", "repository", "role"),
              [("fixture-q", "qwen", 17, "Python", "original", "fixture", "positive")])
    write_csv(input_dir / "scores.csv", ("audit_id", "method", "score"), [("fixture-q", "lexical", 1)])
    write_csv(input_dir / "translations.csv",
              ("pair_id", "language", "condition", "compile", "ordinary", "retained", "overlap"), [])
    execute("audit.py", "--config", config_path, "--ledger", private, "--inputs", input_dir,
            "--output", output_dir, "--demo")
    decisions = read_csv(output_dir / "decisions.csv")
    full = next(row for row in decisions if row["subset"] == "4" and row["method"] == "functional")
    require(float(full["p"]) == 1 / 16, "Exact p-value differs from all-favorable fixture result")
    require(not (output_dir / "all.ready").exists(), "Partial fixture data marked complete")
    require(paired_p([0] * 200, [0] * 200) == 1, "All ties must give p=1")
    require(paired_p([1] * 200, [0] * 200) == 2 ** -200, "Exact tail mismatch")
    require(rank_p(2, [0] * 98, 99) is None, "Insufficient calibration must stay unavailable")
    require(rank_p(2, [0] * 99, 99) == 0.01, "Target calibration resolution mismatch")
    require(word_overlap("def tail(items): return items[-1] if items else None",
                         "fn end(xs: &[i64]) -> Option<i64> { xs.last().copied() }") == 0,
            "Figure 2 example tokens unexpectedly overlap")


if __name__ == "__main__":
    with TemporaryDirectory(prefix="a10-smoke-") as folder:
        smoke(Path(folder))
    print("Smoke passed; no manuscript result files were populated.")