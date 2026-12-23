"""Invoke an author-supplied pinned compiler harness inside isolated Docker containers."""

import argparse
import json
from pathlib import Path
import re
from subprocess import run, TimeoutExpired
from uuid import uuid4

from io_utils import read_jsonl, require, write_jsonl


def execute(image, job):
    if job["upstream_status"] != "ok":
        return {"status": "upstream", "values": []}
    name = f"a10-audit-{uuid4().hex}"
    command = [
        "docker", "run", "--rm", "-i", "--name", name, "--log-driver", "none",
        "--network", "none", "--read-only",
        "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--memory", "768m", "--cpus", "1", "--pids-limit", "96",
        "--user", "65532:65532", "--tmpfs", "/tmp:rw,nosuid,nodev,size=128m", image
    ]
    try:
        result = run(command, input=json.dumps(job), text=True, encoding="utf-8",
                     capture_output=True, timeout=30)
    except TimeoutExpired:
        run(["docker", "rm", "-f", name], capture_output=True, timeout=10, check=False)
        return {"status": "timeout", "values": []}
    if result.returncode in {125, 126, 127}:
        raise RuntimeError(f"Docker runner failed to start (exit {result.returncode})")
    if result.returncode:
        return {"status": "invalid", "values": [], "compiled": False}
    if len(result.stdout.encode("utf-8")) > 65536:
        return {"status": "invalid", "values": []}
    try:
        reply = json.loads(result.stdout)
    except ValueError:
        return {"status": "invalid", "values": []}
    require(reply["status"] in {"ok", "syntax", "timeout", "runtime", "invalid"},
            "The harness returned an invalid status")
    require(isinstance(reply["values"], list), "The harness must return a list of typed values")
    compiled = reply.get("compiled", reply["status"] in {"ok", "runtime"})
    require(type(compiled) is bool, "Compilation status must be boolean")
    return {"status": reply["status"], "values": reply["values"], "compiled": compiled}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jobs", type=Path)
    parser.add_argument("replies", type=Path)
    parser.add_argument("--image", required=True, help="Reviewed runner image pinned by OCI SHA-256 digest")
    args = parser.parse_args()
    require(re.fullmatch(r"[\w./:-]+@sha256:[0-9a-f]{64}", args.image), "Use a pinned, reviewed image")
    require(not args.replies.exists(), "Reply file already exists")
    fields = ("audit_id", "pair_id", "attempt", "language", "condition")
    write_jsonl(args.replies, (
        {**{field: job[field] for field in fields if field in job}, **execute(args.image, job)}
        for job in read_jsonl(args.jobs)
    ))


if __name__ == "__main__":
    main()