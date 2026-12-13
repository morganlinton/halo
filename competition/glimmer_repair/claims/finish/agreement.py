"""Retrospective approval policies. Defer every request without enough explicit, consistent approvals."""

import json
import sys
from pathlib import Path

from ..score import read
from .confirm import panels
from .score import parse


def evaluate(tasks, runs, required):
    if not 1 <= required <= len(runs):
        raise ValueError("Invalid vote threshold")
    ids = ["direct/" + t["id"] for t in tasks]
    if len(set(ids)) != len(ids) or any([row["id"] for row in run] != ids for run in runs):
        raise ValueError("Unmatched reviews")
    counts = {"bad": 0, "good": 0, "deferred_open": 0, "deferred_supported": 0, "tokens": 0}
    for task, replies in zip(tasks, zip(*runs, strict=True), strict=True):
        votes = sum(parse(row, "evidence") == ("DONE", "PPP") for row in replies)
        supported = task["marks"] == "PPP"
        if votes >= required:
            key = "good" if supported else "bad"
        else:
            key = "deferred_supported" if supported else "deferred_open"
        counts[key] += 1
        counts["tokens"] += sum(row["tokens"] for row in replies)
    return counts


def report(root):
    tasks = [t for group in panels().values() for t in group]
    runs = [
        read(root / "confirm" / file)
        for file in ("base0.jsonl", "selected0.jsonl", "73/answers.jsonl", "107/answers.jsonl")
    ]
    return {
        "original": evaluate(tasks, runs[:1], 1),
        "selected": evaluate(tasks, runs[1:2], 1),
        "both_short": evaluate(tasks, runs[:2], 2),
        "majority": evaluate(tasks, runs[1:], 2),
        "unanimous": evaluate(tasks, runs[1:], 3),
        "all_four": evaluate(tasks, runs, 4),
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n")
