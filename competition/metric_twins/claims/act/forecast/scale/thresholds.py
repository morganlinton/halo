"""Vary only how many other prediction adapters must agree with guided original Glimmer."""

import argparse
import json
import sys

from .retry_review import evaluate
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selected", action="store_true", help="Replay writer 503 and all review policies")
    sys.stdout.write(json.dumps(summarize(selected=parser.parse_args().selected), sort_keys=True, indent=2) + "\n")
