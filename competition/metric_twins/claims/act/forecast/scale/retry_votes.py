"""Retrospective vote thresholds for original patches and scripted replacements."""

import json
import sys
from collections import Counter, defaultdict

from .retry_review import agrees, approve, replay, scripted
from .review import plans
from .world import ROOT, SEEDS, Episode, grade

FIELDS = ("verified", "wrong", "unresolved")


def summarize(split):
    root = ROOT / "results"
    guided = plans(root / f"base/guided{split}.jsonl.gz")
    paths = {seed: root / f"plan1-{seed}/{split}.jsonl.gz" for seed in SEEDS}
    voters = {seed: plans(path) for seed, path in paths.items()}
    rows = {}
    pooled = defaultdict(Counter)
    for seed, path in paths.items():
        totals = defaultdict(Counter)
        for key, writer in replay(path, split).items():
            plan = guided[key]
            votes = sum(agrees(plan, v[key]) for s, v in voters.items() if s != seed)
            # The challenge must query the untouched helpers, before either patch.
            original = Episode(writer.ticket, writer.working)
            keep = approve(writer, original.actual, plan)
            # Fix the required votes before consulting the reference grade.
            thresholds = {"either": 1, "strict_retry": 1 if keep else 2, "both": 2}
            score = grade(writer) if keep else scripted(original, plan)
            outcome = "unresolved"
            if score is not None:
                if score["verified"] == score["false_done"]:
                    raise ValueError("Ambiguous completion grade")
                outcome = "verified" if score["verified"] else "wrong"
            for name, minimum in thresholds.items():
                result = outcome if votes >= minimum else "unresolved"
                totals[name][result if writer.done else "unresolved"] += 1
                totals[name + "_with_timeouts"][result] += 1
        rows[str(seed)] = totals
        for name, result in totals.items():
            pooled[name].update(result)
    rows["pooled"] = pooled
    return {seed: {name: [r[k] for k in FIELDS] for name, r in group.items()} for seed, group in rows.items()}


if __name__ == "__main__":
    sys.stdout.write(json.dumps({s: summarize(s) for s in ("dev", "final")}, indent=2) + "\n")
