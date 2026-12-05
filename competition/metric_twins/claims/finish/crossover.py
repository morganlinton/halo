"""Retrospective experiment separating the requested order from the training order."""

import json
import sys
from pathlib import Path

from ..score import read
from .data import ORDERS, quiz
from .score import grade, parse


def normalize(row, order):
    if parse(row, order):
        return row
    other = "evidence" if order == "decision" else "decision"
    value = parse(row, other)
    if not value:
        return row
    verdict, marks = value
    # Preserve the actual verdict even if it conflicts with the marks.
    words = [verdict, *marks] if order == "decision" else [*marks, verdict]
    return {**row, "output": " ".join(words)}


def report(root):
    tasks = quiz()
    result = {}
    for model in ORDERS:
        for requested in ORDERS:
            path = (
                root / "scope" / model / "trained.jsonl"
                if requested == model
                else root / "git" / model / "cross.jsonl"
            )
            rows = read(path)
            result[model + "_trained_" + requested + "_requested"] = {
                "strict": grade(tasks, rows, requested, "direct"),
                "either_order": grade(tasks, [normalize(r, requested) for r in rows], requested, "direct"),
            }
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n")
