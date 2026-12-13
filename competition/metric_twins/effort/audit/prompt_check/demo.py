"""Render all arithmetic replies offline with the original prompts."""

import json
import sys
from pathlib import Path

from .design import MODES, POLICY, data, edit
from .score import by_prompt, sql


def render(dest):
    by = by_prompt(Path(__file__).parent / "results")
    cases = list(data.fresh())
    models = {}
    for name in by["plain"]:
        arm, seed = ("base", "41") if name == "base" else name.split("-")
        rows = sql.load(POLICY / "verifier/results" / seed / (arm + ".jsonl"))
        old = {r["id"]: r["output"] for r in rows}
        models[name] = [[old[k], *[by[m][name][k] for m in MODES]] for k, _, _ in cases]
    payload = {
        "guides": [data.GUIDE, *[edit(data.GUIDE + "\n", m).strip() for m in MODES]],
        "cases": [[k, q["content"].removeprefix(data.GUIDE + "\n"), v] for k, q, v in cases],
        "models": models,
    }
    template = Path(__file__).with_name("demo.html").read_text()
    dest.write_text(template.replace("/*DATA*/null", json.dumps(payload, allow_nan=False).replace("<", "\\u003c")))


if __name__ == "__main__":
    render(Path(sys.argv[1]))
