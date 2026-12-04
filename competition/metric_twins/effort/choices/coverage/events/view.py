"""Standalone replay. Show the field meaning before calculating missing IDs."""

import json
import sys
from pathlib import Path

from .build import records
from .score import decide, read, report, threshold


def render(root):
    rows = list(records("test"))
    scores = report(root)
    votes = {}
    for name, modes in scores.items():
        pred = read(root / f"{name}.jsonl")
        t = threshold(pred)
        votes[name] = {mode: [decide(r, pred, mode, t) for r in rows] for mode in modes}
    data = json.dumps([rows, scores, votes]).replace("<", r"\u003c")
    return Path(__file__).with_name("view.html").read_text().replace("/*DATA*/null", data)


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(render(Path(sys.argv[1])))
