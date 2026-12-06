"""Vary only how many other prediction adapters must agree with guided original Glimmer."""

import json
import sys

from .retry_review import evaluate
from .review import plans
from .world import ROOT, SEEDS


def summarize():
    root = ROOT / "results"
    archived = json.loads((root / "retry-review.json").read_text())["final"]
    guided = plans(root / "base/guidedfinal.jsonl.gz")
    paths = {seed: root / f"plan1-{seed}/final.jsonl.gz" for seed in SEEDS}
    votes = {seed: plans(path) for seed, path in paths.items()}
    if any(set(v) != set(guided) for v in votes.values()):
        raise ValueError("Prediction coverage differs across voters")
    results = {}
    for seed, path in paths.items():
        others = [vote for s, vote in votes.items() if s != seed]
        rows = {str(n): dict(evaluate(path, "final", guided, others, minimum_votes=n)["agreement"]) for n in range(3)}
        original = archived[f"plan1-{seed}"]
        if rows["0"] != original["retry"] or rows["2"] != original["agreement"]:
            raise ValueError("Threshold endpoints disagree with the frozen replay")
        results[str(seed)] = rows
    return results


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), sort_keys=True, indent=2) + "\n")
