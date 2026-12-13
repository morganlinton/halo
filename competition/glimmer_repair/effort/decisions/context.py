"""Optional descriptive context from public METR scores. No model inputs or training."""

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import mean, median

SHA = "609f904f4b6ae32129388da89d036e00bac511ad94223d2be1e58fc2b45b55cd"


def probabilities(bits):
    n, passed = len(bits), sum(bits)
    if n < 2 or any(b not in (0, 1) for b in bits):
        raise ValueError("Need at least two binary outcomes")
    failed = n - passed
    return 1 - Fraction(failed * (failed - 1), n * (n - 1)), Fraction(passed * (passed - 1), n * (n - 1))


def study(rows, source=None, same_scaffold=False, minimum=30):
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if row["alias"] == "human" or not row["task_version"] or (source and row["task_source"] != source):
            continue
        if same_scaffold and not row["scaffold"]:
            continue
        key = (row["task_source"], row["task_id"], row["task_version"], row["scaffold"] if same_scaffold else "")
        groups[row["alias"]][key].append(row["score_binarized"])
    rates = {name: {k: probabilities(v) for k, v in items.items() if len(v) >= 2} for name, items in groups.items()}
    pairs = flips = material = ties = 0
    for left, right in combinations(rates.values(), 2):
        shared = left.keys() & right.keys()
        if len(shared) < minimum:
            continue
        a, b = (mean(left[k][i] - right[k][i] for k in shared) for i in (0, 1))
        pairs += 1
        ties += a * b == 0
        flips += a * b < 0
        material += a * b < 0 and min(abs(a), abs(b)) >= Fraction(1, 100)
    gaps = [mean(a - b for a, b in values.values()) for values in rates.values() if len(values) >= minimum]
    return {
        "comparisons": pairs,
        "ties_on_either_metric": ties,
        "strict_reversals": flips,
        "reversals_both_margins_at_least_one_point": material,
        "aliases_with_enough_observations": len(gaps),
        "median_within_alias_gap": float(median(gaps)) if gaps else None,
    }


def analyze(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Expected the pinned public snapshot")
    rows = list(map(json.loads, raw.splitlines()))
    if len({r["run_id"] for r in rows}) != len(rows):
        raise ValueError("Repeated run identifiers")
    return {
        "all": study(rows),
        "same_scaffold": study(rows, same_scaffold=True),
        "swaa": study(rows, source="SWAA"),
        "minimum_100": study(rows, minimum=100),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    sys.stdout.write(json.dumps(analyze(parser.parse_args().path), indent=2) + "\n")
