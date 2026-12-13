"""Build the offline routing quiz inspector from verified predictions."""

import argparse
import json
import tempfile
from pathlib import Path

from ...evaluate import execute, reference, unwrap
from .quiz import DDL, GUIDE, RULES
from .report import HELD, HERE, answers, checked


def render(folder, output):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "quiz"
        tasks = checked(root)
        logs = [
            {table: reference(root / db, "SELECT * FROM " + table)["rows"] for table in ("calls", "labels")}
            for db in tasks[0]["fixtures"]
        ]
        for task in tasks:
            task["models"] = {}
        for mode in ("plain", "worked"):
            names = [
                "base",
                *json.loads((HELD / "weights.json").read_text()),
                *(f"shuffled-{seed}" for seed in (41, 42, 43)),
            ]
            for name in names:
                source = folder.parent / "control" if name.startswith("shuffled-") else folder
                predictions = answers(tasks, source / f"{mode}-{name}.jsonl")
                for task in tasks:
                    sql = predictions[task["id"]]
                    actual = execute([root / db for db in task["fixtures"]], unwrap(sql))
                    task["models"][mode + "-" + name] = {"sql": sql, "actual": actual}
        data = {"tasks": tasks, "logs": logs, "guide": GUIDE, "rules": RULES, "schema": DDL}
        output.write_text(
            (HERE / "explore.html").read_text().replace("/*DATA*/", json.dumps(data).replace("<", r"\u003c"))
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render(args.folder, args.output)
