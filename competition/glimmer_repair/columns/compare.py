"""Compare the new arms and historical controls on the same development questions."""

import argparse
import json
import sys
from pathlib import Path
from statistics import mean

from ..schema_practice.compare import SEEDS

PRIOR = Path(__file__).resolve().parents[1] / "schema_practice" / "results"


def measures(row):
    errors = row["errors"]
    layouts = row["by_layout"]
    return {
        "pairs": row["pairs"],
        "consistent": row["consistent"],
        "valid": row["valid"],
        "item": row["item"],
        "whole": row["whole"],
        "missing_names": errors.get("missing_column", 0) + errors.get("missing_table", 0),
        "wrong_result": errors.get("wrong_result", 0),
        "whole_as_item": sum(v["whole_answered_as_item"] for v in layouts.values()),
        **{name + "_pairs": v["pairs"] for name, v in layouts.items()},
    }


def compare(root):
    trials = {}
    for seed in SEEDS:
        current = root / f"seed-{seed}"
        prior = PRIOR / current.name
        new = json.loads((current / "comparison.json").read_text())
        old = json.loads((prior / "comparison.json").read_text())
        training = json.loads((current / "training-counts.json").read_text())
        arms = ("vanilla", "paired")
        expected = {f"columns-{arm}-{seed}" for arm in arms}
        if set(training) != expected or set(new) != expected | {"base"}:
            raise ValueError("Incomplete comparison")
        tokens = set()
        for log in training.values():
            if log["steps"] != 22 or float(log["epoch"]) != 1:
                raise ValueError("Incomplete training")
            tokens.add(log["training"]["num_unmasked_output_tokens_seen"])
        if len(tokens) != 1 or min(tokens) <= 0:
            raise ValueError("Unmatched supervised token counts")
        if new["base"] != old["base"]:
            raise ValueError("Investigate changed baseline before comparing historical scores")
        trial = {"base": measures(new["base"])}
        for arm in arms:
            trial["prior-" + arm] = measures(old[f"rotate-{arm}-{seed}"])
            trial[arm] = measures(new[f"columns-{arm}-{seed}"])
        trials[seed] = trial
    means = {arm: {key: mean(t[arm][key] for t in trials.values()) for key in row} for arm, row in trials[41].items()}
    return {
        "seeds": trials,
        "means": means,
        "paired_minus_regular": [t["paired"]["pairs"] - t["vanilla"]["pairs"] for t in trials.values()],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    sys.stdout.write(json.dumps(compare(parser.parse_args().root), indent=2) + "\n")
