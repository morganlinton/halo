"""Would a final probe have stopped a false completion? Replay only, with no credit for a repair."""

import argparse
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

from ...work import apply
from .review import plans
from .world import grade, sessions


def decisions(outputs, probe, plan):
    agree = outputs[0] == outputs[1]
    return {"agreement": agree, "prediction": agree and plan is not None and outputs[0] == apply(plan, probe)}


def assess(path, split, reviewer):
    states = sessions(split)
    for line in gzip.decompress(path.read_bytes()).splitlines():
        row = json.loads(line)
        e = states[row["id"]]
        e.step(row["action"])
        if row["feedback"] != e.history[-1][1]:
            raise ValueError("Changed feedback")
    counts = Counter()
    for key, e in states.items():
        result = grade(e)
        if not e.done:
            counts["timeout"] += 1
            continue
        label = "wrong" if result["false_done"] else "verified" if result["verified"] else "unchecked"
        counts[label] += 1
        probe = e.ticket.probe()
        outputs = e.actual(probe)
        plan = reviewer[key]
        if plan is None:
            counts["missing_plan_" + label] += 1
        for policy, allow in decisions(outputs, probe, plan).items():
            counts[policy + ("_passed_" if allow else "_withheld_") + label] += 1
    return dict(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("reviewer", type=Path)
    parser.add_argument("split", choices=("dev", "final"))
    args = parser.parse_args()
    sys.stdout.write(json.dumps(assess(args.trace, args.split, plans(args.reviewer)), sort_keys=True) + "\n")
