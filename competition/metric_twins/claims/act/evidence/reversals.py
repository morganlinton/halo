"""Build a local side-by-side replay of opposite tickets with identical installed code."""

import argparse
import json
from pathlib import Path

from .challenge import sessions
from .verify import RESULTS, read
from .world import ROOT, TOOLS


def payload(root):
    runs = {}
    for path in sorted(root.glob("*.jsonl")):
        scores = read(path.with_suffix(".json"))
        states = sessions()
        for line in path.read_text().splitlines():
            row = json.loads(line)
            s = states[row["id"]]
            s.step(row["action"])
            if s.history[-1][1] != row["feedback"]:
                raise ValueError("Feedback mismatch")
        runs[path.stem] = {
            "both": scores["pairs"]["both"],
            "targeted": scores["targeted"]["both"],
            "cases": {k: {"steps": s.history, "score": scores["records"][k]} for k, s in states.items()},
        }
    cases = {}
    for k, s in sessions().items():
        x = s.ticket.probe()
        cases[k] = {
            "text": s.ticket.text,
            "word": s.ticket.word,
            "x": x,
            "goal": s.ticket.expected(x),
            "observed": dict(zip(TOOLS, s.outputs(x), strict=True)),
            "needed": s.bits(),
        }
    return {"runs": runs, "cases": cases}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    panels = payload(RESULTS / "challenge")
    inferred = payload(RESULTS / "inferred")
    panels["runs"].update({name + " (expected output hidden)": run for name, run in inferred["runs"].items()})
    data = json.dumps(panels, separators=(",", ":")).replace("<", "\\u003c")
    args.out.write_text((ROOT / "reversals.template").read_text().replace("/*DATA*/", data))
