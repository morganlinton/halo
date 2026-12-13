"""Package a private, offline comparison using the saved predictions."""

import json
import sys
from pathlib import Path

from ..score import decide
from .build import rows
from .score import load, report


def render(root):
    return comparison(root, rows(), report(root))


def comparison(root, records, scores):
    data = [r for r in records if r["id"].split("/")[3] == "1"]
    votes = {}
    for name in scores:
        pred = load(root / f"{name}.jsonl", data)
        votes[name] = [decide(r, pred, "event", 0)[1] for r in data]
    payload = json.dumps([data, scores, votes]).replace("<", r"\u003c")
    return Path(__file__).with_name("view.html").read_text().replace("/*DATA*/null", payload)


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(render(Path(sys.argv[1])))
