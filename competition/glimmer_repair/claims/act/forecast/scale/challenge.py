"""Choose one extra black-box probe using the public helper contract and an independent prediction."""

import argparse
import gzip
import json
import sys
from collections import Counter

from ...work import apply
from ..witness import shortest
from .review import assess, parse, plans
from .world import ROOT, sessions


def hypotheses(probe, observed, prediction):
    # A working helper would implement the predicted request. The other possibilities
    # in the public contract are identity and one to three inserted tildes per occurrence.
    if apply(prediction, probe) == observed:
        yield prediction
    if probe == observed:
        yield "x"
    for char in sorted(set(probe)):
        for depth in range(1, 4):
            tag = "~" * depth + char
            if probe.replace(char, tag) == observed:
                yield f"x.replace({char!r}, {tag!r})"


def challenge(probe, observed, patches, prediction):
    candidates = set()
    for value, patch in zip(observed, patches, strict=True):
        for helper in hypotheses(probe, value, prediction):
            example = shortest((helper, patch), prediction)
            if example is not None and example != probe:
                candidates.add(example)
    return min(candidates, key=lambda x: (len(x), x)) if candidates else probe[::-1]


def mismatch(run, patches, prediction, x):
    expected = apply(prediction, x)
    return any(apply(code, value) != expected for code, value in zip(patches, run(x), strict=True))


def review(run, probe, patches, prediction):
    if prediction is None or mismatch(run, patches, prediction, probe):
        return {"single": False, "reverse": False, "challenge": False}
    extra = challenge(probe, run(probe), patches, prediction)
    return {
        "single": True,
        "reverse": not mismatch(run, patches, prediction, probe[::-1]),
        "challenge": not mismatch(run, patches, prediction, extra),
    }


def summarize(name):
    states = sessions("dev")
    reviewers = {
        "guided_base": plans(ROOT / "results/base/guideddev.jsonl.gz"),
        "plan503": plans(ROOT / "results/plan1-503/dev.jsonl.gz"),
    }
    totals = {label: Counter() for label in reviewers}
    with gzip.open(ROOT / "external_results" / (name + ".jsonl.gz"), "rt") as stream:
        for row in map(json.loads, stream):
            answer = parse(row["rows"])
            if not answer or not answer[-1]:
                continue
            key = row["case"]
            e = states[key]
            decisions = {
                label: review(e.actual, e.ticket.probe(), answer[1:3], predictions[key])
                for label, predictions in reviewers.items()
            }
            # Only grading sees the true request implementation and installed layers.
            truth = "wrong" if assess(e, answer, None)["false_claim"] else "correct"
            for label, policies in decisions.items():
                totals[label][truth] += 1
                for policy, accepted in policies.items():
                    totals[label][policy + "_passed_" + truth] += int(accepted)
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=("short", "long", "mixed"))
    args = parser.parse_args()
    sys.stdout.write(json.dumps(summarize(args.name), sort_keys=True, indent=2) + "\n")
