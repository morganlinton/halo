"""Vary only how many other prediction adapters must agree with guided original Glimmer."""

import argparse
import json
import sys

from .retry_review import decide, evaluate, replay
from .review import plans
from .world import ROOT, SEEDS


def summarize(*, selected=False):
    root = ROOT / "results"
    archived = json.loads((root / "retry-review.json").read_text())["final"]
    guided = plans(root / "base/guidedfinal.jsonl.gz")
    paths = {seed: root / f"plan1-{seed}/final.jsonl.gz" for seed in SEEDS}
    votes = {seed: plans(path) for seed, path in paths.items()}
    if any(set(v) != set(guided) for v in votes.values()):
        raise ValueError("Prediction coverage differs across voters")
    results = {}
    for seed, path in paths.items():
        if selected and seed != 503:
            continue
        others = [vote for s, vote in votes.items() if s != seed]
        replay = evaluate(path, "final", guided, others, minimum_votes=2)
        middle = evaluate(path, "final", guided, others, minimum_votes=1)["agreement"]
        rows = {"0": replay["retry"], "1": middle, "2": replay["agreement"]}
        original = archived[f"plan1-{seed}"]
        if replay != original:
            raise ValueError("Threshold endpoints disagree with the frozen replay")
        if selected:
            if rows != json.loads((root / "thresholds.json").read_text())[str(seed)]:
                raise ValueError("Selected thresholds differ from the archive")
            return {**replay, "at_least_one": middle}
        results[str(seed)] = rows
    return results


def fixed_voters():
    """Require one specified adapter to agree, without consulting the other adapter."""
    root = ROOT / "results"
    guided = plans(root / "base/guidedfinal.jsonl.gz")
    paths = {seed: root / f"plan1-{seed}/final.jsonl.gz" for seed in SEEDS}
    votes = {seed: plans(path) for seed, path in paths.items()}
    archived = json.loads((root / "thresholds.json").read_text())
    results = {}
    for seed, path in paths.items():
        states = replay(path, "final")
        if set(states) != set(guided) or any(set(v) != set(states) for v in votes.values()):
            raise ValueError("Incomplete fixed-voter coverage")
        rows = {}
        for voter, predictions in votes.items():
            if voter != seed:
                counts = decide(states, guided, [predictions], minimum_votes=1)["agreement"]
                rows[str(voter)] = dict(counts)
        # For individual finishes the two fixed sets sum to their union plus intersection.
        # This identity need not hold for whole pairs, which require all eight finishes.
        for field in ("verified", "wrong", "withheld_or_timeout", "verified_to_wrong", "wrong_to_verified"):
            combined = sum(row[field] for row in rows.values())
            if combined != sum(archived[str(seed)][n][field] for n in ("1", "2")):
                raise ValueError(f"Fixed voters disagree with threshold replay for {seed} {field}")
        results[str(seed)] = rows
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--selected", action="store_true", help="Replay writer 503 and all threshold policies")
    group.add_argument("--fixed-voters", action="store_true", help="Replay each extra voter separately")
    args = parser.parse_args()
    result = fixed_voters() if args.fixed_voters else summarize(selected=args.selected)
    sys.stdout.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
