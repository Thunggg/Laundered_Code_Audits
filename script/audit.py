"""Validate experiment records and export the tables and plots read by LaTeX."""

import argparse
from collections import defaultdict
from itertools import product
import json
from pathlib import Path
from statistics import mean, stdev

from io_utils import read_csv, read_jsonl, require, write_atomic, write_csv
from score import METHODS, audit_subsets, observed_pairs, rank_p


BASELINES = METHODS[:-1]
ROLES = {"positive", "negative", "calibration", "filler", "base"}
CONDITIONS = {"original", "translated", "adaptive", "rename"}


def load_audits(folder, config):
    audits = {}
    units = set()
    for row in read_csv(folder / "audits.csv"):
        ident = row["audit_id"]
        condition = row["condition"]
        language = row["language"]
        row["seed"] = int(row["seed"])
        require(ident and ident not in audits, f"Duplicate audit ID: {ident}")
        require(row["role"] in ROLES and condition in CONDITIONS, f"Invalid role/condition: {ident}")
        require(row["model"] in config["models"] and row["seed"] in config["seeds"], f"Unknown model/seed: {ident}")
        allowed = ["Python"] if condition in {"original", "rename"} else config["languages"]
        require(language in allowed, f"Invalid training language for {condition}: {ident}")
        require(row["repository"], f"Missing repository key: {ident}")
        unit = tuple(row[field] for field in ("model", "seed", "language", "condition", "repository", "role"))
        require(unit not in units, f"Duplicate audit unit: {unit}")
        units.add(unit)
        audits[ident] = row
    return audits


def read_outcome_groups(folder, audits):
    groups = defaultdict(list)
    for row in read_csv(folder / "outcomes.csv"):
        ident = row["audit_id"]
        require(ident in audits, f"Unknown execution audit: {ident}")
        groups[ident].append(row)
    return groups


def load_scores(folder, audits):
    scores, calibration = {}, defaultdict(list)
    for row in read_csv(folder / "scores.csv"):
        ident, method = row["audit_id"], row["method"]
        require(ident in audits and method in BASELINES, f"Unknown score key: {ident}/{method}")
        key = ident, method
        require(key not in scores, f"Duplicate baseline score: {key}")
        value = float(row["score"])
        scores[key] = value
        meta = audits[ident]
        if meta["role"] == "calibration":
            calibration[(meta["model"], meta["language"], method)].append(value)
    return scores, calibration


def make_decisions(folder, config, ledger, audits):
    rows = []
    for ident, outcomes in read_outcome_groups(folder, audits).items():
        if audits[ident]["role"] == "calibration":
            continue
        pairs = observed_pairs(outcomes, ledger, config["completion_attempts"])
        for subset, p_value, count, released, withheld in audit_subsets(pairs, config["subsets"]):
            rows.append((ident, "functional", subset, p_value, int(p_value <= config["alpha"]),
                         count, released, withheld))

    scores, calibration = load_scores(folder, audits)
    for (ident, method), value in sorted(scores.items()):
        meta = audits[ident]
        if meta["role"] != "calibration":
            reference = calibration[(meta["model"], meta["language"], method)]
            p_value = rank_p(value, reference, config["calibration_minimum"])
            decision = int(p_value <= config["alpha"]) if p_value is not None else None
            rows.append((ident, method, str(config["canaries"]), p_value, decision, len(reference), "", ""))
    return rows


def translation_reports(folder, config, ledger):
    by_pair = {pair["id"]: pair["category"] for pair in ledger}
    groups = defaultdict(list)
    seen = set()
    for row in read_csv(folder / "translations.csv"):
        ident, language, condition = (row[key] for key in ("pair_id", "language", "condition"))
        key = ident, language, condition
        require(key not in seen and ident in by_pair, f"Invalid or repeated translation: {key}")
        require(
            (condition in {"adaptive", "translated"} and language in config["languages"])
            or (condition == "rename" and language == "Python"),
            f"Invalid translation condition or language: {key}"
        )
        seen.add(key)
        did_compile, ordinary, retained = (int(row[name]) for name in ("compile", "ordinary", "retained"))
        require(0 <= retained <= ordinary <= did_compile <= 1, f"Invalid outcome: {key}")
        overlap = float(row["overlap"])
        require(0 <= overlap <= 1, f"Invalid word overlap: {key}")
        for category in (by_pair[ident], "all"):
            groups[(language, condition, category)].append((did_compile, ordinary, retained, overlap))
    report = []
    for key, records in sorted(groups.items()):
        compiled, ordinary, retained, overlap = zip(*records)
        retained_count = sum(retained)
        report.append((*key, len(records), sum(compiled), sum(ordinary), retained_count,
                       mean(retained), retained_count / sum(ordinary) if sum(ordinary) else None,
                       mean(overlap), mean(o for c, o in zip(compiled, overlap) if c)
                       if sum(compiled) else None))
    return groups, report


def aggregate(config, audits, decisions, translations):
    models, languages, seeds = config["models"], config["languages"], config["seeds"]
    full = str(config["canaries"])
    positive, negative = {}, defaultdict(list)
    for ident, method, subset, _, decision, *_ in decisions:
        if decision is None:
            continue
        row = audits[ident]
        key = (row["model"], row["language"], row["condition"], row["seed"], method, subset)
        if row["role"] == "positive":
            require(key not in positive, f"Expected one positive repository per primary cell: {key}")
            positive[key] = decision
        elif row["role"] == "negative":
            negative[key].append(decision)

    def positive_vector(model_set, language_set, condition, method, subset):
        keys = [(model, language, condition, seed, method, subset)
                for model, language, seed in product(model_set, language_set, seeds)]
        return [positive[key] for key in keys] if all(key in positive for key in keys) else []

    cells = list(product(models, languages))
    vectors = [[positive_vector([model], [language], "translated", method, full)
                for model, language in cells] for method in METHODS]
    main = []
    for row_index, method in enumerate(METHODS):
        values = [method]
        for col_index, observations in enumerate(vectors[row_index]):
            if not observations:
                values.append("--")
                continue
            value = mean(observations)
            formatted = f"{value:.2f}({stdev(observations):.2f})"
            peer_vectors = [other[col_index] for other in vectors]
            if all(peer_vectors) and value == max(mean(peer) for peer in peer_vectors):
                formatted = r"\textbf{" + formatted + "}"
            values.append(formatted)
        main.append(values)

    gap = []
    for index, language in enumerate(["Python", *languages], 1):
        condition = "original" if language == "Python" else "translated"
        values = [positive_vector(models, [language], condition, method, full) for method in BASELINES]
        gap.append([index, *(mean(group) if group else None for group in values)])

    ablation = []
    for size in config["subsets"]:
        vector = positive_vector(models, languages, "translated", "functional", str(size))
        ablation.append([size, mean(vector) if vector else None])

    adaptive = []
    for index, language in enumerate(languages, 1):
        row = [index]
        for condition in ("translated", "adaptive"):
            records = translations[(language, condition, "all")]
            row.append(mean(record[2] for record in records) if len(records) == int(full) else None)
        adaptive.append(row)

    fpr = []
    by_language = defaultdict(list)
    required = config["negative_repositories_per_seed"]
    for model, language, seed in product(models, languages, seeds):
        row = negative[(model, language, "translated", seed, "functional", full)]
        require(len(row) <= required, "Too many primary negative audit units in a model/language/seed cell")
        by_language[language].append(row)
    for index, language in enumerate(languages, 1):
        groups = by_language[language]
        fpr.append([index, mean(value for group in groups for value in group)
                    if all(len(group) == required for group in groups) else None])

    operating = []
    for language in languages:
        values = [language]
        for condition in ("translated", "adaptive"):
            records = translations[(language, condition, "all")]
            values.append(f"{sum(row[2] for row in records)}/{len(records)}"
                          if len(records) == int(full) else "--")
        for model in models:
            groups = [negative[(model, language, "translated", seed, "functional", full)]
                      for seed in seeds]
            values.append(f"{sum(map(sum, groups))}/{required * len(seeds)}"
                          if all(len(group) == required for group in groups) else "--")
        operating.append(values)

    return {
        "operating": (("language", "standard", "normalized", "qfpr", "dfpr"), operating),
        "main": (("method", "qjava", "qgo", "qrust", "djava", "dgo", "drust"), main),
        "gap": (("x", *BASELINES), gap),
        "ablation": (("x", "power"), ablation),
        "adaptive": (("x", "standard", "normalized"), adaptive),
        "fpr": (("x", "fpr"), fpr)
    }


def export(folder, tables):
    folder.mkdir(parents=True, exist_ok=True)
    complete = {}
    for name in (*tables, "all"):
        (folder / (name + ".ready")).unlink(missing_ok=True)
    for name, (fields, rows) in tables.items():
        write_csv(folder / (name + ".csv"), fields, rows)
        complete[name] = all(value not in (None, "--") for row in rows for value in row[1:])
    complete["all"] = all(complete.values())
    for name, ready in complete.items():
        if ready:
            write_atomic(folder / (name + ".ready"), lambda handle: handle.write("complete\n"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--inputs", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    config = json.loads(args.config.read_text(encoding="utf-8"))
    ledger = read_jsonl(args.ledger)
    require(len(config["seeds"]) >= 3, "Use at least three independent training seeds")
    require(config["alpha"] == 0.01, "Only the registered alpha is supported")
    require(config["calibration_minimum"] >= 99, "Rank test cannot resolve 0.01 below 99 controls")
    require(config["models"] == ["qwen", "deepseek"] and config["languages"] == ["Java", "Go", "Rust"],
            "CSV schema requires the registered model and language order")
    require(config["subsets"] == sorted(set(config["subsets"]))
            and 0 < min(config["subsets"]) <= max(config["subsets"]) == config["canaries"],
            "Invalid subset order or count")
    require(len(ledger) == config["canaries"], "Ledger count differs from protocol")
    is_demo = any(row["demo"] for row in ledger)
    require(is_demo == args.demo, "Demo ledger and invocation disagree")
    manuscript_results = Path(__file__).resolve().parents[1] / "results"
    require(not args.demo or args.output.resolve() != manuscript_results,
            "Demo fixtures must use a separate output directory")

    audits = load_audits(args.inputs, config)
    decisions = make_decisions(args.inputs, config, ledger, audits)
    translations, translation_table = translation_reports(args.inputs, config, ledger)
    figures = aggregate(config, audits, decisions, translations)
    export(args.output, figures)
    detail_fields = ("audit_id", "model", "seed", "language", "condition", "repository", "role",
                     "method", "subset", "p", "flag", "n", "released_hits", "null_hits")
    write_csv(args.output / "decisions.csv", detail_fields, (
        (entry[0], *(audits[entry[0]][field] for field in detail_fields[1:7]), *entry[1:])
        for entry in decisions
    ))
    write_csv(args.output / "survival_by_class.csv",
              ("language", "condition", "category", "attempted", "compiled", "ordinary", "retained",
               "survival", "conditional_survival", "mean_overlap", "mean_compiled_overlap"), translation_table)
    print(f"Scored {len(audits)} audit units and exported {len(figures)} manuscript data files")


if __name__ == "__main__":
    main()