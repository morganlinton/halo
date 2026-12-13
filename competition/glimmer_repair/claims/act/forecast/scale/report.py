"""Replay compact action records and compare seeds on the same request pairs."""

import argparse
import gzip
import itertools
import json
import random
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from .run import score
from .world import SEEDS, load


def replay(path, split, hidden=False):
    with tempfile.TemporaryDirectory() as directory:
        trace = Path(directory) / "actions.jsonl"
        trace.write_bytes(gzip.decompress(path.read_bytes()))
        return score(trace, split, hidden)


def contrast(control, treatment, families):
    """One paired difference per ticket, averaged over matched training seeds."""
    if not control or control.keys() != treatment.keys():
        raise ValueError("Unmatched training seeds")
    seeds = sorted(control)
    grouped = defaultdict(list)
    wins = Counter()
    false_change = 0
    for seed in seeds:
        left, right = control[seed], treatment[seed]
        if set(left) != set(families) or set(right) != set(families):
            raise ValueError("Missing or unexpected ticket")
        for key in families:
            wins[seed] += right[key]["whole_pair"] - left[key]["whole_pair"]
            false_change += right[key]["false_done"] - left[key]["false_done"]
    for key, family in sorted(families.items()):
        grouped[family].append(sum(treatment[s][key]["whole_pair"] - control[s][key]["whole_pair"] for s in seeds))
    denominator = len(families) * len(seeds)
    rng = random.Random(673)
    draws = sorted(
        sum(sum(rng.choices(group, k=len(group))) for group in grouped.values()) / denominator for _ in range(10000)
    )
    lower, upper = draws[249], draws[9749]
    gain = sum(wins.values()) / denominator
    # Sensitivity to treating an entire operation family as the independent unit.
    family_totals = [sum(group) for group in grouped.values()]
    observed = abs(sum(family_totals))
    flips = [
        abs(sum(sign * value for sign, value in zip(signs, family_totals, strict=True)))
        for signs in itertools.product((-1, 1), repeat=len(family_totals))
    ]
    return {
        "paired_gain": gain,
        "family_sign_flip_two_sided": sum(value >= observed for value in flips) / len(flips),
        "interval": [lower, upper],
        "net_pairs_by_seed": dict(wins),
        "false_change": false_change,
        "passes_rule": gain > 0 and lower > 0 and sum(x > 0 for x in wins.values()) >= 2 and false_change <= 0,
        "family_gain": {k: sum(v) / (len(v) * len(seeds)) for k, v in grouped.items()},
        "omit_family_gain": {
            k: (sum(wins.values()) - sum(v)) / (denominator - len(v) * len(seeds))
            for k, v in grouped.items()
            if len(v) < len(families)
        },
    }


def summarize(root, split):
    families = {r["id"]: r["family"] for r in load(split)}
    runs = {}
    arms = defaultdict(dict)
    for path in sorted(root.glob("*/" + split + ".jsonl.gz")):
        label = path.parent.name
        result = replay(path, split)
        groups = defaultdict(Counter)
        for key, row in result["pairs"].items():
            groups[families[key]].update(row)
        runs[label] = {"trace": result["trace"], "totals": result["totals"], "families": dict(groups)}
        if label != "base":
            arm, seed = label.rsplit("-", 1)
            arms[arm][int(seed)] = result["pairs"]
            runs[label]["adapter"] = (path.parent / "weights.sha256").read_text().strip()
        hidden = path.with_name("hidden.jsonl.gz")
        if split == "dev" and hidden.exists():
            blind = replay(hidden, split, True)
            runs[label]["hidden"] = {"trace": blind["trace"], "totals": blind["totals"]}
    if "base" not in runs or any(
        set(arms[a]) != set(SEEDS) for a in ("plain1", "compare1", "plan1", "plain2", "compare2")
    ):
        raise ValueError("Incomplete comparison")
    return {
        "quiz_sha256": load("solvable")[split]["sha256"],
        "runs": runs,
        "primary": contrast(arms["plain1"], arms["compare1"], families),
        "prediction_only": contrast(arms["plain1"], arms["plan1"], families),
        "exploratory_cross_dose": contrast(arms["plain1"], arms["compare2"], families),
        "second_pass": contrast(arms["plain2"], arms["compare2"], families),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("split", choices=("dev", "final"))
    args = parser.parse_args()
    sys.stdout.write(json.dumps(summarize(args.root, args.split), sort_keys=True, indent=2) + "\n")
