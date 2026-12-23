import csv
import json
from pathlib import Path
from tempfile import NamedTemporaryFile


def read_jsonl(path):
    with Path(path).open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_atomic(path, write):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        mode="w", prefix=path.name + ".", dir=path.parent, delete=False,
        encoding="utf-8", newline=""
    ) as handle:
        temporary = Path(handle.name)
        try:
            write(handle)
        except Exception:
            handle.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def write_jsonl(path, records):
    def write(handle):
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    write_atomic(path, write)


def write_csv(path, fields, rows):
    def write(handle):
        writer = csv.writer(handle)
        writer.writerow(fields)
        writer.writerows(rows)
    write_atomic(path, write)


def require(condition, message):
    if not condition:
        raise ValueError(message)