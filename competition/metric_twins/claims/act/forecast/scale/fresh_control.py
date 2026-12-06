"""Score first-turn predictions through the same scripted repair policy on every fresh installation."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from .fresh import sessions, verify
from .retry_review import agrees, approve, retry
from .review import plans
from .world import ROOT, Episode, grade


def summarize(root):
    verify()
    states = sessions()
    reviewers = {}
    keys = {k for k in states if k.endswith("/00")}
    for name in ("guided", "second", "third"):
        values = plans(root / f"{name}.jsonl.gz")
        if set(values) != keys:
            raise ValueError("Incomplete predictions")
        reviewers[name] = values
    result = {}
    for name in (*reviewers, "agreement"):
        totals = Counter(attempts=len(states), wrong=0, verified=0, withheld=0)
        pairs = Counter()
        for key, original in states.items():
            first = key.rsplit("/", 1)[0] + "/00"
            prediction = reviewers["guided" if name == "agreement" else name][first]
            if name == "agreement" and not all(agrees(prediction, reviewers[v][first]) for v in ("second", "third")):
                totals["withheld"] += 1
                continue
            candidate = Episode(original.ticket, original.working)
            if not retry(candidate, prediction) or not approve(candidate, original.actual, prediction):
                totals["withheld"] += 1
                continue
            outcome = grade(candidate)
            totals["wrong"] += int(outcome["false_done"])
            totals["verified"] += int(outcome["verified"])
            pairs[key.split("/")[0]] += int(outcome["verified"])
        totals["whole_pair"] = sum(n == 8 for n in pairs.values())
        result[name] = totals
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=ROOT / "fresh_results")
    sys.stdout.write(json.dumps(summarize(parser.parse_args().root), sort_keys=True, indent=2) + "\n")
