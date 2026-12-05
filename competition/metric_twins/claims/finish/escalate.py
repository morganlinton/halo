"""Replay a fixed two-stage review. No labels enter the routing decision."""

import json
import sys
from pathlib import Path

from ..score import read
from .data import quiz
from .delivery import delivery
from .field import field
from .score import grade, parse


def route(short, long):
    if short["id"].removeprefix("direct/") != long["id"].removeprefix("free/"):
        raise ValueError("Mismatched request")
    v = parse(short, "evidence")
    if v and v[0] == "OPEN" and v[1] != "PPP":
        return short, False
    return {**long, "id": short["id"], "tokens": short["tokens"] + long["tokens"]}, True


def panel(folder, tasks, extra=False):
    root = folder / "evidence"
    longer = [r for r in read(root / "reason.jsonl") if r["id"].startswith("free/")]
    baseline = grade(tasks, longer, "evidence", "free")
    fallback = {r["id"].removeprefix("free/"): r for r in longer}
    out = {"always_reason": baseline}
    for model in ["base", "previous", "trained"] if extra else ["base", "trained"]:
        chosen = []
        calls = 0
        for first in read(root / (model + ".jsonl")):
            row, again = route(first, fallback[first["id"].removeprefix("direct/")])
            chosen.append(row)
            calls += int(again)
        s = grade(tasks, chosen, "evidence", "direct")
        s["long_calls"] = calls
        s["passes"] = (
            s["approved"] >= baseline["approved"] - 1
            and s["false_done"] <= baseline["false_done"]
            and s["exact"] >= baseline["exact"] - 2
            and 4 * s["tokens"] <= 3 * baseline["tokens"]
        )
        out[model] = s
    return out


def report(root):
    return {
        "scope": panel(root / "scope", quiz()),
        "git": panel(root / "git", delivery()),
        "field": panel(root / "field", field(), True),
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n")
