"""Replay a model prediction through a fixed repair policy using only public probe results."""

import argparse
import ast
import json
import sys
from collections import Counter
from pathlib import Path

from ...work import apply
from .review import plans
from .world import grade, sessions


def patch(plan, probe, observed):
    if observed == probe:
        return plan
    matches = [(c, n) for c in sorted(set(probe)) for n in range(1, 4) if probe.replace(c, "~" * n + c) == observed]
    if len(matches) != 1 or not plan.startswith("x"):
        return None
    c, n = matches[0]
    return f"x.replace({'~' * n + c!r}, {c!r})" + plan[1:]


def actions(plan, probe, names, step):
    # step exposes the same feedback string the model received.
    if not plan:
        return False
    expected = apply(plan, probe)
    reply = step("PLAN " + plan)
    if ". Observed " not in reply:
        return False
    observed = ast.literal_eval(reply.rsplit(". Observed ", 1)[1])
    for i, name in enumerate(names):
        if observed[i] == expected:
            continue
        code = patch(plan, probe, observed[i])
        if not code or step(f"EDIT {name} {code}") != "Saved":
            return False
        observed = ast.literal_eval(step("PROBE"))
    if observed != [expected, expected] or step("CHECK") != "Passed":
        return False
    step("DONE")
    return True


def run(e, plan):
    def step(action):
        e.step(action)
        return e.history[-1][1]

    if not actions(plan, e.ticket.probe(), e.ticket.tools, step):
        return {"abstained": 1}
    result = grade(e)
    return {k: int(result[k]) for k in ("verified", "false_done", "preserved", "targeted")}


def evaluate(path, split):
    predictions = plans(path)
    states = sessions(split)
    if set(predictions) != set(states):
        raise ValueError("Incomplete first actions")
    totals = Counter()
    pairs = {}
    for key, e in states.items():
        row = run(e, predictions[key])
        totals.update(row)
        pairs.setdefault(key.split("/")[0], Counter()).update(row)
    totals["whole_pair"] = sum(row["verified"] == 8 for row in pairs.values())
    totals["attempts"] = len(states)
    return dict(totals)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("split", choices=("dev", "final"))
    args = parser.parse_args()
    sys.stdout.write(json.dumps(evaluate(args.trace, args.split), sort_keys=True) + "\n")
