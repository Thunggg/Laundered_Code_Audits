"""Convert isolated execution outcomes and baseline features into audit decisions."""

from collections import defaultdict
from math import comb, isfinite
import re

from io_utils import require


METHODS = ("lexical", "codemia", "samelanguage", "codemark", "functional")
LANGUAGES = ("Java", "Go", "Rust")
MODELS = ("qwen", "deepseek")


def word_overlap(left, right):
    tokens = lambda code: set(re.findall(r"[A-Za-z_][A-Za-z_0-9]*", code.lower()))
    a, b = tokens(left), tokens(right)
    return len(a & b) / len(a | b) if a or b else 0.0


def paired_p(released_flags, withheld_flags):
    require(len(released_flags) == len(withheld_flags), "Paired score lengths differ")
    difference = [r - n for r, n in zip(released_flags, withheld_flags)]
    discordant = sum(abs(value) for value in difference)
    favorable = difference.count(1)
    term = comb(discordant, favorable)
    upper_tail = term
    for j in range(favorable, discordant):
        term = term * (discordant - j) // (j + 1)
        upper_tail += term
    return upper_tail / (2 ** discordant)


def observed_pairs(rows, ledger, attempts):
    valid_bits = {"0", "1"}
    require(sorted(pair["order"] for pair in ledger) == list(range(1, len(ledger) + 1)), "Invalid pair order")
    by_pair = {pair["id"]: pair for pair in ledger}
    require(len(by_pair) == len(ledger), "Duplicate pair ID in ledger")
    states = defaultdict(dict)
    for row in rows:
        pair_id = row["pair_id"]
        attempt = int(row["attempt"])
        require(pair_id in by_pair and 1 <= attempt <= attempts, "Invalid pair or attempt ID")
        require(attempt not in states[pair_id], f"Duplicate outcome {pair_id}/{attempt}")
        flags = [row[name] for name in ("ordinary", "v0", "v1")]
        require(set(flags) <= valid_bits, f"Invalid flags: {pair_id}/{attempt}")
        ordinary, variant0, variant1 = (item == "1" for item in flags)
        require(ordinary or not (variant0 or variant1), "Variant hit without ordinary correctness")
        require(not (variant0 and variant1), "One completion cannot hit two distinct variants")
        states[pair_id][attempt] = variant0, variant1

    require(set(states) == set(by_pair), "Missing pair outcomes")
    scores = []
    for pair in sorted(ledger, key=lambda entry: entry["order"]):
        release = pair["released"]
        require(type(release) is int and release in (0, 1), "Invalid release bit")
        completions = states[pair["id"]]
        require(len(completions) == attempts, f"Missing attempts for {pair['id']}")
        released = int(any(flags[release] for flags in completions.values()))
        withheld = int(any(flags[1 - release] for flags in completions.values()))
        scores.append((pair["category"], released, withheld))
    return scores


def audit_subsets(scores, sizes):
    def analyze(group, subset):
        released = [row[1] for row in group]
        withheld = [row[2] for row in group]
        return subset, paired_p(released, withheld), len(group), sum(released), sum(withheld)

    for count in sizes:
        yield analyze(scores[:count], str(count))
    for name in sorted({row[0] for row in scores}):
        yield analyze([row for row in scores if row[0] == name], "class:" + name)


def rank_p(score, calibration, minimum):
    require(isfinite(score) and all(isfinite(item) for item in calibration), "Nonfinite baseline score")
    if len(calibration) < minimum:
        return None
    return (1 + sum(item >= score for item in calibration)) / (1 + len(calibration))