"""Score one complete event-scope prediction file using the isolated SQLite worker."""

import json
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path

from ....evaluate import equivalent, execute, unwrap
from .scope_practice import FIXTURES


def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def score(tasks, predictions):
    if [p["id"] for p in predictions] != [t["id"] for t in tasks] or not tasks:
        raise ValueError("Expected one answer per task in prompt order")
    outcomes = {}
    pairs = {}
    with tempfile.TemporaryDirectory() as tmp:
        for i, (task, prediction) in enumerate(zip(tasks, predictions, strict=True)):
            paths = []
            for j, rows in enumerate(FIXTURES):
                path = Path(tmp) / f"{i}-{j}"
                with closing(sqlite3.connect(path)) as db:
                    db.execute(task["schema"])
                    table = db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchone()[0]
                    db.executemany(f"INSERT INTO {table} VALUES(?,?,?)", rows)
                    db.commit()
                paths.append(path)
            results = execute(paths, unwrap(prediction["output"]))
            passed = [
                ("error" not in r and equivalent(r, {"columns": 1, "rows": [[expected]]}, False))
                for r, expected in zip(results, task["answers"], strict=True)
            ]
            outcomes[task["id"]] = passed
            pairs.setdefault(task["pair"], []).append(all(passed))
    if any(len(v) != 2 for v in pairs.values()):
        raise ValueError("Incomplete pair")
    return {
        "correct": sum(map(all, outcomes.values())),
        "pairs": sum(map(all, pairs.values())),
        "fixture_passes": outcomes,
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(score(read(Path(sys.argv[1])), read(Path(sys.argv[2]))), indent=2) + "\n")
