"""Replay the first stable pair with a runnable numerical base error."""

import json
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path

from ....evaluate import execute, unwrap
from ..witness.scope_score import read
from .design import QUIZ
from .fixtures import make

KEY = "new/0/1/0"


def row(path):
    return next(item for item in read(path) if item["id"] == KEY)


def render(folder, output):
    report = json.loads((folder / "report.json").read_text())
    stable = set.intersection(*(set(report["fresh"][f"contract-{s}"]["solved"]) for s in (41, 42, 43)))
    candidate = next(
        k + "/" + str(side)
        for k in sorted(stable - set(report["fresh"]["base"]["solved"]))
        for side in (0, 1)
        if report["details"]["base"][k + "/" + str(side)]["counts"].get("wrong_number")
    )
    if candidate != KEY:
        raise ValueError("Example selection changed")
    sql = {
        "Original": row(folder / "41/base.jsonl")["output"],
        **{f"Contract {s}": row(folder / str(s) / "contract.jsonl")["output"] for s in (41, 42, 43)},
    }
    with tempfile.TemporaryDirectory() as tmp:
        paths = [Path(tmp) / str(i) for i in range(4)]
        for i, path in enumerate(paths):
            gold = make(path, QUIZ[0], [[(3, 3)], [(i, 3)]], True)[2]
            if gold[1] != [0, 2 / 3, 1, 1][i]:
                raise ValueError("Unexpected draw probability")
        outputs = {
            name: [dict(answer["rows"])["B"] for answer in execute(paths, unwrap(q))] for name, q in sql.items()
        }
        with closing(sqlite3.connect(paths[0])) as db:
            if db.execute("SELECT green,invocations FROM verification WHERE runner='B'").fetchall() != [(0, 3)]:
                raise ValueError("Unexpected opening row")
    if outputs["Original"][0] != 1 or any(outputs[f"Contract {s}"][0] != 0 for s in (41, 42, 43)):
        raise ValueError("Opening predictions changed")
    payload = json.dumps(
        {"sql": sql, "outputs": outputs, "prompt": row(folder / "41/prompts.jsonl")["messages"][0]["content"]},
        allow_nan=False,
    ).replace("<", "\\u003c")
    output.write_text(Path(__file__).with_name("demo.html").read_text().replace("/*DATA*/null", payload))


if __name__ == "__main__":
    render(Path(sys.argv[1]), Path(sys.argv[2]))
