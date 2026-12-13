"""Replay the fixed comparison from complete prediction files."""

import argparse
import json
import sys
from pathlib import Path

from .grade import grade, rows

SEEDS = (41, 42, 43)
PRIMARY = "vanilla-41"
RUNS = (
    "base",
    *(f"{arm}-{seed}" for seed in SEEDS for arm in ("vanilla", "paired")),
    *(f"{arm}-repeat-{seed}" for seed in SEEDS[1:] for arm in ("base", PRIMARY)),
)


def contrast(before, after):
    if not before or before.keys() != after.keys():
        raise ValueError("Pair populations differ")
    cells = {"gained": [], "lost": [], "both_correct": [], "both_missed": []}
    for pair in sorted(before):
        cell = (("both_missed", "gained"), ("lost", "both_correct"))[before[pair]][after[pair]]
        cells[cell].append(pair)
    return {"difference": len(cells["gained"]) - len(cells["lost"]), **cells}


def compare(root, predictions, split):
    tasks = rows(root / f"{split}.jsonl")
    results, pairs = {}, {}
    for run in RUNS:
        result = grade(root, predictions / (run + ".jsonl"), split)
        results[run] = result["summary"]
        failures = [d for d in result["details"] if d["status"] != "correct"]
        results[run]["executable_errors"] = sum(d["valid_sql"] for d in failures)
        results[run]["misses"] = failures
        passed = {}
        for task, detail in zip(tasks, result["details"], strict=True):
            key = task["pair"]
            passed[key] = passed.get(key, True) and detail["status"] == "correct"
        pairs[run] = passed
    matched = {str(s): contrast(pairs[f"vanilla-{s}"], pairs[f"paired-{s}"]) for s in SEEDS}
    differences = [m["difference"] for m in matched.values()]
    return {
        "split": split,
        "pairs": len(pairs["base"]),
        "selected_minus_base": contrast(pairs["base"], pairs[PRIMARY]),
        "paired_minus_ordinary": matched,
        "mean_difference_in_pairs": sum(differences) / len(differences),
        "sign_reversal": min(differences) < 0 < max(differences),
        "runs": results,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--split", required=True, choices=("dev", "test"))
    args = parser.parse_args()
    sys.stdout.write(json.dumps(compare(args.root, args.predictions, args.split), indent=2) + "\n")
