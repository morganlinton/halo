"""Render actual paired executions, with every observed silent switch query available."""

import json
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path

from ..witness.scope_score import read
from . import design


def table(root, fixture):
    which, layout, j, changed = map(int, fixture.split("-"))
    path = root / fixture
    if not path.exists():
        design.make(path, list(design.histories())[j], which, layout, changed)
    with closing(sqlite3.connect(path)) as db:
        cursor = db.execute("SELECT * FROM snap ORDER BY unit,work_id")
        return [[c[0] for c in cursor.description], *cursor.fetchall()]


def render(folder, output):
    report = json.loads((folder / "report.json").read_text())
    prompts = {r["id"]: r["messages"][0]["content"] for r in design.prompts()}
    scores = []
    cases = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, model in report["models"].items():
            label, _, seed = name.partition("-")
            path = folder / (seed or "41") / ((label if label in ("bound", "varied") else name) + ".jsonl")
            sql = {r["id"]: r["output"] for r in read(path)}
            s = model["summary"]
            c = s["totals"]
            scores.append(
                [
                    name,
                    s["robust"],
                    *s["layouts"],
                    s["affected"],
                    c.get("silent_switch", 0),
                    c.get("initial_correct", 0),
                    c.get("invalid_result", 0) + c.get("execution_failure", 0),
                ]
            )
            for key, item in model["details"].items():
                if "silent_switch" not in item["examples"]:
                    continue
                example = item["examples"]["silent_switch"]
                _, which, layout, j, side = key.split("/")
                index = int(j) * 2 + int(side)
                stale = design.SCHEMAS[int(layout)][-2:]
                states = []
                for mode in ("before", "after"):
                    e = example[mode]
                    states.append(
                        {
                            "table": table(Path(tmp), e["fixture"]),
                            "actual": dict(e["actual"]["rows"]),
                            "expected": dict(zip("AB", e["expected"], strict=True)),
                        }
                    )
                cases.append(
                    {
                        "name": name,
                        "id": key,
                        "prompt": prompts[key],
                        "stale": stale,
                        "sql": sql[key],
                        "reference": design.reference(int(which), int(layout), index),
                        "states": states,
                    }
                )
    payload = json.dumps({"scores": scores, "cases": cases}, allow_nan=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    output.write_text(Path(__file__).with_name("demo.html").read_text().replace("/*DATA*/null", payload))


if __name__ == "__main__":
    render(Path(sys.argv[1]), Path(sys.argv[2]))
