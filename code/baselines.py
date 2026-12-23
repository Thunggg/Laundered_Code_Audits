"""Score frozen per-audit feature bundles with output-only baseline adaptations."""

import argparse
from math import exp, isfinite
from pathlib import Path
from statistics import mean

from io_utils import read_jsonl, require, write_csv
from score import word_overlap


def numeric_features(bundle):
    lexical, exact, length = [], [], []
    execution, watermark = [], []
    for candidate in bundle["candidates"]:
        reference = candidate["reference"]
        hypotheses = candidate["completions"]
        require(hypotheses, "A candidate is missing its registered completions")
        lexical.append(max(word_overlap(reference, hypothesis) for hypothesis in hypotheses))
        exact.append(int(any(reference.strip() == hypothesis.strip() for hypothesis in hypotheses)))
        length.append(max(min(len(hypothesis), len(reference)) / max(1, len(hypothesis), len(reference))
                          for hypothesis in hypotheses))
        for field, feature in (("execution_hits", execution), ("watermark_hits", watermark)):
            if field in candidate:
                values = candidate[field]
                require(len(values) == len(hypotheses) and all(type(value) is bool for value in values),
                        f"{field} must contain one named-hit boolean per completion")
                feature.append(int(any(values)))
    require(lexical, "An audit bundle has no candidates")
    require(not execution or len(execution) == len(lexical), "Partial execution baseline")
    require(not watermark or len(watermark) == len(lexical), "Partial CodeMark baseline")
    return (
        [mean(lexical), mean(exact), mean(length)],
        mean(execution) if execution else None,
        mean(watermark) if watermark else None
    )


def fit_shadow(shadows):
    """Fit a small regularized logistic model to independent labeled shadow audits."""
    data = [(numeric_features(row)[0], row["label"]) for row in shadows]
    require({outcome for _, outcome in data} == {0, 1}, "Both shadow exposure classes required")
    weights = [0.0] * 4
    for _ in range(300):
        gradient = [0.0] * 4
        for features, outcome in data:
            design = [1.0, *features]
            estimated = logistic(sum(weight * value for weight, value in zip(weights, design)))
            for j, value in enumerate(design):
                gradient[j] += (estimated - outcome) * value
        for j in range(4):
            regularization = 0.02 * weights[j] if j else 0.0
            weights[j] -= 0.2 * (gradient[j] / len(data) + regularization)
    require(all(isfinite(weight) for weight in weights), "Nonfinite shadow model")
    return weights


def logistic(value):
    return 1 / (1 + exp(-max(-60, min(60, value))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundles", type=Path)
    parser.add_argument("shadows", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    bundles, shadows = read_jsonl(args.bundles), read_jsonl(args.shadows)
    bundle_ids = {row["audit_id"] for row in bundles}
    shadow_ids = {row["audit_id"] for row in shadows}
    require(len(bundle_ids) == len(bundles) and len(shadow_ids) == len(shadows), "Repeated audit ID")
    require(not bundle_ids & shadow_ids, "Shadow and target audits must be separate")
    weights = fit_shadow(shadows)
    rows = []
    for bundle in bundles:
        audit_id = bundle["audit_id"]
        features, execution, watermark = numeric_features(bundle)
        rows.append((audit_id, "lexical", features[0]))
        rows.append((audit_id, "codemia", logistic(sum(w * x for w, x in zip(weights, [1.0, *features])))))
        if execution is not None:
            rows.append((audit_id, "samelanguage", execution))
        if watermark is not None:
            rows.append((audit_id, "codemark", watermark))
    write_csv(args.output, ("audit_id", "method", "score"), rows)


if __name__ == "__main__":
    main()