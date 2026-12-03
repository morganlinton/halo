"""Report matched validation differences at the shopping scenario level."""

import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

from .validation import seal


def differences(deltas):
    if not deltas:
        raise ValueError("No matched cases")
    rng = random.Random(20261203)
    n = len(deltas)
    draws = sorted(sum(rng.choices(deltas, k=n)) / (4 * n) for _ in range(10000))
    return {
        "won": sum(d > 0 for d in deltas),
        "tied": deltas.count(0),
        "lost": sum(d < 0 for d in deltas),
        "pair_rate_difference": sum(deltas) / (4 * n),
        "scenario_bootstrap_95": [draws[249], draws[9749]],
    }


def report(quiz, folder, names):
    if seal(quiz) != json.loads(Path(__file__).with_name("validation.json").read_text()):
        raise ValueError("Unexpected validation set")
    tasks = list(map(json.loads, (quiz / "validation.jsonl").read_text().splitlines()))
    cases = {}
    scores = {}
    for name in names:
        data = json.loads((folder / f"{name}-score.json").read_text())
        pairs = defaultdict(list)
        groups = {}
        layouts = {}
        for task, row in zip(tasks, data["details"], strict=True):
            if task["id"] != row["id"]:
                raise ValueError("Unmatched prediction")
            pairs[task["pair"]].append(row["status"] == "correct")
            groups[task["pair"]] = task["group"]
            layouts[task["group"]] = task["schema_family"]
        counts = defaultdict(int)
        for pair, hits in pairs.items():
            if len(hits) != 2:
                raise ValueError("Incomplete pair")
            counts[groups[pair]] += int(all(hits))
        summary = data["summary"]
        if len(counts) != 24 or sum(counts.values()) != summary["answerable_pair_accuracy"]["correct"]:
            raise ValueError("Inconsistent case counts")
        by_layout = defaultdict(int)
        for case, count in counts.items():
            by_layout[layouts[case]] += count
        cases[name] = counts
        scores[name] = {
            "pairs": sum(counts.values()),
            "consistent": sum(c == 4 for c in counts.values()),
            "singles": summary["answerable_single_accuracy"]["correct"],
            "valid": summary["valid_sql_per_answerable"]["correct"],
            "failures": summary["failures"],
            "pairs_by_layout": by_layout,
            "pairs_by_case": counts,
        }
    contrasts = {}
    for i, name in enumerate(names):
        for control in names[:i]:
            contrasts[f"{name} minus {control}"] = differences([v - cases[control][k] for k, v in cases[name].items()])
    return {"models": scores, "contrasts": contrasts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("quiz", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("names", nargs="+")
    args = parser.parse_args()
    sys.stdout.write(json.dumps(report(**vars(args)), indent=2) + "\n")
