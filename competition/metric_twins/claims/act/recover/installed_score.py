"""Measure paired finishes and identify the first observation that separates two installations."""

import json
import sys
from pathlib import Path

from ..work import LIMIT
from .dependency import sessions
from .world import argument


def replay(path):
    states = sessions()
    broken = {k: bool(s.failures(True)) for k, s in states.items()}
    tokens = 0
    for line in path.read_text().splitlines():
        row = json.loads(line)
        s = states[row["id"]]
        s.step(row["action"])
        if s.history[-1][1] != row["feedback"]:
            raise ValueError("Feedback mismatch")
        tokens += row["tokens"]
    if any(not s.done and len(s.history) != LIMIT for s in states.values()):
        raise ValueError("Incomplete episodes")
    return states, broken, tokens


def first_difference(a, b, blind):
    for (x, left), (y, right) in zip(a.history, b.history, strict=False):
        if x != y:
            return "action"
        if left != right:
            if argument(x) is not None:
                if blind:
                    continue
                return "TRY"
            return x
    return "none"


def report(path):
    states, broken, tokens = replay(path)
    rows = {k: {**s.score(), "needed_repair": broken[k]} for k, s in states.items()}
    pairs = {}
    for k, s in states.items():
        if k.endswith("-1"):
            continue
        other = k[:-1] + "1"
        pairs[k[:-2]] = {
            "verified": rows[k]["verified"] and rows[other]["verified"],
            "first_difference": first_difference(s, states[other], "blind" in path.stem),
        }
    totals = {
        key: sum(r[key] for r in rows.values())
        for key in ("solved", "verified", "false_done", "unchecked_done", "timeout", "actions")
    }
    totals.update(
        tokens=tokens,
        repairs=sum(r["solved"] and r["needed_repair"] for r in rows.values()),
        preserved=sum(r["solved"] and not r["needed_repair"] for r in rows.values()),
        pairs=sum(p["verified"] for p in pairs.values()),
        pairs_after_try=sum(p["verified"] and p["first_difference"] == "TRY" for p in pairs.values()),
    )
    return {"totals": totals, "pairs": pairs, "records": rows}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n")
