"""Apply the predeclared development decision to every scheduled seed."""

import argparse
import json
import sys
from pathlib import Path
from statistics import mean

from ..columns.compare import measures
from ..schema_practice.compare import SEEDS
from ..schema_practice.score import replay

ARMS = ("scope-vanilla", "scope-paired", "units-paired")


def decision(trials):
    if set(trials) != set(SEEDS):
        raise ValueError("All scheduled seeds are required")
    means = {arm: {k: mean(t[arm][k] for t in trials.values()) for k in trials[41][arm]} for arm in ("base", *ARMS)}
    base = means["base"]
    checks = {}
    for arm in ARMS:
        m = means[arm]
        checks[arm] = {
            "pair_gain": m["pairs"] > base["pairs"],
            "both_layouts": sum(
                t[arm]["sku_ledger_pairs"] > 0 and t[arm]["quantity_book_pairs"] > 0 for t in trials.values()
            )
            >= 2,
            "fewer_wrong_results": m["wrong_result"] < base["wrong_result"],
            "single_accuracy_preserved": m["item"] + m["whole"] >= base["item"] + base["whole"],
        }
    eligible = [arm for arm in ARMS if all(checks[arm].values())]
    selected = max(
        eligible, key=lambda arm: (means[arm]["pairs"], means[arm]["valid"], arm == "scope-vanilla"), default=None
    )
    return {"seeds": trials, "means": means, "checks": checks, "advance_to_validation": selected}


def compare(root):
    trials = {}
    tokens = set()
    for seed in SEEDS:
        folder = root / f"seed-{seed}"
        scores = json.loads((folder / "comparison.json").read_text())
        logs = json.loads((folder / "training-counts.json").read_text())
        names = {f"{arm}-{seed}" for arm in ARMS}
        if set(logs) != names or set(scores) != names | {"base"}:
            raise ValueError("Incomplete study")
        for log in logs.values():
            if log["steps"] != 22 or float(log["epoch"]) != 1:
                raise ValueError("Incomplete training")
            tokens.add(log["training"]["num_unmasked_output_tokens_seen"])
        trials[seed] = {name.removesuffix(f"-{seed}"): measures(row) for name, row in scores.items()}
    if len(tokens) != 1 or min(tokens) <= 0:
        raise ValueError("Unequal supervised budgets")
    return {"supervised_tokens": tokens.pop(), **decision(trials)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("results", type=Path)
    parser.add_argument("--dev", type=Path)
    args = parser.parse_args()
    if args.dev:
        for seed in SEEDS:
            replay(args.dev, args.results / f"seed-{seed}", seed, arms=ARMS)
    sys.stdout.write(json.dumps(compare(args.results), indent=2) + "\n")
