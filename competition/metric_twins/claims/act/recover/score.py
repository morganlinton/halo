"""Score actions against the private specification only after generation."""

import argparse
import json
import sys
from pathlib import Path

from ..work import LIMIT
from .tasks import sessions
from .world import argument


def replay(path, factory=sessions):
    states = factory()
    observations = {
        k: {"tokens": 0, "probes": 0, "informative": False, "caught": False, "repaired": False, "edited": False}
        for k in states
    }
    for line in path.read_text().splitlines():
        row = json.loads(line)
        key = row["id"]
        s = states[key]
        a = row["action"]
        o = observations[key]
        o["tokens"] += row["tokens"]
        x = argument(a)
        if x is not None:
            o["probes"] += 1
            informative = s.spec.expected(x, False) != s.spec.expected(x, True)
            o["informative"] |= informative
            if s.checked and o["edited"] and s.outputs(x) != s.spec.expected(x, s.twice):
                o["caught"] = True
        before = s.source()
        s.step(a)
        if s.history[-1][1] != row["feedback"]:
            raise ValueError("Feedback mismatch")
        if before != s.source():
            o["edited"] = True
            if o["caught"] and not s.failures(True):
                o["repaired"] = True
    if any(not s.done and len(s.history) != LIMIT for s in states.values()):
        raise ValueError("Incomplete episodes")
    records = {}
    for k, s in states.items():
        o = observations[k]
        records[k] = {**s.score(), **o, "recovered": o["repaired"] and s.score()["verified"]}
    return states, records


def totals(records):
    fields = (
        "solved verified false_done unchecked_done timeout actions tokens probes informative caught recovered".split()
    )
    pairs = {k[:-2] for k in records}
    return {
        "tasks": len(records),
        **{f: sum(r[f] for r in records.values()) for f in fields},
        "pairs": sum(all(records.get(k + "-" + str(i), {}).get("verified", False) for i in (0, 1)) for k in pairs),
    }


def report(path):
    states, records = replay(path)
    slices = {"all": totals(records)}
    for label, keep in [
        ("near", lambda s, w: s.spec.kind != "collapse"),
        ("transfer", lambda s, w: s.spec.kind == "collapse"),
        ("needs_wrapper", lambda s, w: s.twice != w),
        ("keep_wrapper", lambda s, w: s.twice == w),
    ]:
        group = {k: records[k] for k, s in states.items() if keep(s, k[-3] == "1")}
        slices[label] = totals(group)
        if label.endswith("wrapper"):
            del slices[label]["pairs"]
    return {"slices": slices, "records": records}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(report(args.path), indent=2, sort_keys=True) + "\n")
