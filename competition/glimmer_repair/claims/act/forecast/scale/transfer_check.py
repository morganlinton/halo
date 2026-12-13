"""Post-hoc review of final agent patches with a fresh input selected without the answer key."""

import gzip
import json
import sys
from collections import Counter, defaultdict

from .challenge import review
from .review import plans
from .world import ROOT, Episode, grade, sessions


def evaluate(trace, reviewers):
    states = sessions("final")
    with gzip.open(trace, "rt") as stream:
        for row in map(json.loads, stream):
            e = states[row["id"]]
            e.step(row["action"])
            if e.history[-1][1] != row["feedback"]:
                raise ValueError("Changed feedback")
    totals = {name: Counter() for name in reviewers}
    retained = defaultdict(Counter)
    for key, e in states.items():
        if not e.done:
            for counts in totals.values():
                counts["timeout"] += 1
            continue
        # Fresh identity wrappers expose only black-box helper calls. The policy
        # applies the visible final return expressions exactly once.
        helpers = Episode(e.ticket, e.working)
        decisions = {
            name: review(helpers.actual, e.ticket.probe(), e.code, predictions[key])
            for name, predictions in reviewers.items()
        }
        result = grade(e)
        label = "wrong" if result["false_done"] else "verified" if result["verified"] else "unchecked"
        for name, policies in decisions.items():
            totals[name][label] += 1
            for policy, accepted in policies.items():
                totals[name][policy + "_passed_" + label] += int(accepted)
                if accepted and result["verified"]:
                    retained[name, policy][key.split("/")[0]] += 1
    for name in reviewers:
        for policy in ("single", "reverse", "challenge"):
            totals[name][policy + "_whole_pair"] = sum(n == 8 for n in retained[name, policy].values())
    return totals


def summarize():
    root = ROOT / "results"
    reviewers = {
        "guided_base": plans(root / "base/guidedfinal.jsonl.gz"),
        "plan503": plans(root / "plan1-503/final.jsonl.gz"),
    }
    return {p.parent.name: evaluate(p, reviewers) for p in sorted(root.glob("*/final.jsonl.gz"))}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), sort_keys=True, indent=2) + "\n")
