"""Score first-turn predictions through the same scripted repair policy on every fresh installation."""

import argparse
import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

from .fresh import replay_writer, sessions, verify
from .independent import load
from .retry_review import agrees, scripted
from .review import plans
from .world import ROOT


def matched(groups, target):
    """Count uniform request subsets retaining exactly the same number of accepted installations."""
    counts = Counter({(0, 0): 1})
    for accepted, wrong in groups.values():
        both = counts.copy()
        for (n, errors), ways in counts.items():
            if n + accepted <= target:
                both[n + accepted, errors + wrong] += ways
        counts = both
    return {str(errors): ways for (n, errors), ways in sorted(counts.items()) if n == target}


def summarize(root, random_control=False):
    verify()
    states = sessions()
    reviewers = {}
    keys = {k for k in states if k.endswith("/00")}
    for name in ("guided", "second", "third"):
        values = plans(root / f"{name}.jsonl.gz")
        if set(values) != keys:
            raise ValueError("Incomplete predictions")
        reviewers[name] = values
    partial = root / "writer-partial.jsonl.gz"
    trace = replay_writer(partial)
    selected = plans(partial)
    if set(selected) != set(states) or sum(e.done or len(e.history) == 7 for e in trace.values()) != 54:
        raise ValueError("Unexpected partial writer coverage")
    external = load(root)
    groups = {}
    result = {}
    for name in (
        *reviewers,
        "agreement",
        "selected_first",
        "majority",
        "external",
        "external_guided",
        "external_selected",
    ):
        totals = Counter(attempts=len(states), wrong=0, verified=0, withheld=0)
        pairs = Counter()
        for key, original in states.items():
            first = key.rsplit("/", 1)[0] + "/00"
            votes = [values[first] for values in reviewers.values()]
            if name == "external":
                prediction = external[first]
            elif name in ("external_guided", "external_selected"):
                prediction = reviewers["guided"][first] if name == "external_guided" else selected[key]
                if not agrees(prediction, external[first]):
                    totals["withheld"] += 1
                    continue
            elif name == "selected_first":
                prediction = selected[key]
            elif name == "majority":
                prediction = next((a for a, b in combinations(votes, 2) if agrees(a, b)), None)
            else:
                prediction = reviewers["guided" if name == "agreement" else name][first]
            if name == "agreement" and not all(agrees(prediction, reviewers[v][first]) for v in ("second", "third")):
                totals["withheld"] += 1
                continue
            outcome = scripted(original, prediction)
            if outcome is None:
                totals["withheld"] += 1
                continue
            if name == "guided":
                group = groups.setdefault(first, [0, 0])
                group[0] += 1
                group[1] += int(outcome["false_done"])
            totals["wrong"] += int(outcome["false_done"])
            totals["verified"] += int(outcome["verified"])
            pairs[key.split("/")[0]] += int(outcome["verified"])
        totals["whole_pair"] = sum(n == 8 for n in pairs.values())
        result[name] = totals
    if random_control:
        target = result["agreement"]["verified"] + result["agreement"]["wrong"]
        return {"eligible_requests": len(groups), "accepted": target, "subsets_by_wrong": matched(groups, target)}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=ROOT / "fresh_results")
    parser.add_argument("--random-control", action="store_true")
    args = parser.parse_args()
    sys.stdout.write(json.dumps(summarize(args.root, args.random_control), sort_keys=True, indent=2) + "\n")
