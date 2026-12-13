"""Build a standalone replay of the model's field judgments."""

import json
import sys
from pathlib import Path

from .build import cases
from .score import report


def render(root):
    scores = report(root)
    models = {}
    for name, v in scores.items():
        if name == "overlap":
            continue
        records = map(json.loads, (root / f"{name}.jsonl").read_text().splitlines())
        models[name] = {
            "exact": v["pairs"]["exact_sources"]["count"],
            "decision": v["pairs"]["decision"]["count"],
            "votes": {r["id"]: r["yes"] > r["no"] for r in records},
        }
    payload = json.dumps([list(cases()), models]).replace("<", r"\u003c")
    return Path(__file__).with_name("view.html").read_text().replace("/*DATA*/null", payload)


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(render(Path(sys.argv[1])))
