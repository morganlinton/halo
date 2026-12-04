"""Standalone replay. Show the field meaning before calculating missing IDs."""

import json
import sys
from pathlib import Path

from . import blind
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
    fresh = blind.rows()
    extra = {}
    answers = {}
    for name in ("base", "event-41", "event-42", "event-43"):
        path = root / "hidden" / f"{name}.jsonl"
        extra[name] = blind.evaluate(path)
        raw = {r["id"]: r for r in map(json.loads, path.read_text().splitlines())}
        answers[name] = {}
        for mode in extra[name]:
            pred = {"event/" + r["id"]: raw[blind.key(r, mode == "visible")] for r in fresh}
            answers[name][mode] = [decide(r, pred, "event", 0) for r in fresh]
    data = json.dumps([[rows, scores, votes], [fresh, extra, answers]]).replace("<", r"\u003c")
    return Path(__file__).with_name("view.html").read_text().replace("/*DATA*/null", data)


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(render(Path(sys.argv[1])))
