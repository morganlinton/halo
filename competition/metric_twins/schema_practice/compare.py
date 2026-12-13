"""Report all scheduled seeds, including regressions, with paired differences."""

import argparse
import json
import sys
from pathlib import Path
from statistics import mean

SEEDS = (41, 42, 43)
METRICS = ("pairs", "consistent", "item", "whole", "valid")


def compare(root):
    trials = {}
    exposure = set()
    for seed in SEEDS:
        folder = root / f"seed-{seed}"
        raw = json.loads((folder / "comparison.json").read_text())
        training = json.loads((folder / "training-counts.json").read_text())
        names = [f"{layout}-{arm}" for layout in ("fixed", "rotate") for arm in ("vanilla", "paired")]
        if set(raw) != {"base", *(f"{name}-{seed}" for name in names)} or set(training) != set(raw) - {"base"}:
            raise ValueError("Missing or unexpected arm")
        for log in training.values():
            if log["steps"] != 22 or float(log["epoch"]) != 1:
                raise ValueError("Incomplete training")
            exposure.add(log["training"]["num_unmasked_output_tokens_seen"])
        trials[seed] = {key.removesuffix(f"-{seed}"): {k: r[k] for k in METRICS} for key, r in raw.items()}
    if len(exposure) != 1:
        raise ValueError("Unequal supervised tokens")
    means = {arm: {k: mean(t[arm][k] for t in trials.values()) for k in METRICS} for arm in trials[41]}
    contrasts = {}
    for left, right in (
        ("fixed-paired", "fixed-vanilla"),
        ("rotate-paired", "rotate-vanilla"),
        ("rotate-vanilla", "fixed-vanilla"),
        ("rotate-paired", "fixed-paired"),
    ):
        contrasts[f"{left} minus {right}"] = [t[left]["pairs"] - t[right]["pairs"] for t in trials.values()]
    return {"supervised_tokens": exposure.pop(), "counts": trials, "mean_counts": means, "pair_differences": contrasts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    sys.stdout.write(json.dumps(compare(parser.parse_args().root), indent=2) + "\n")
