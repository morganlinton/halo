"""Build an offline walkthrough from scored development runs."""

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from ..columns.compare import compare as compare_columns
from ..evaluate import execute, reference, unwrap
from .compare import SEEDS, compare


def tables(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        result = {}
        for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
            cursor = db.execute('SELECT * FROM "' + name.replace('"', '""') + '"')
            result[name] = [[col[0] for col in cursor.description], *cursor.fetchall()]
        return result


def build(dev, root, out, columns=False):
    summary = {"mean_counts": compare_columns(root)["means"]} if columns else compare(root)
    data = {"summary": summary, "columns": columns, "cases": {}, "tasks": {}}
    tasks = data["tasks"]
    paths = {}
    for t in map(json.loads, (dev / "dev.jsonl").read_text().splitlines()):
        group = t["group"]
        files = [dev / f for f in t["fixtures"]]
        if group not in data["cases"]:
            data["cases"][group] = {f.stem: tables(f) for f in files}
        paths[t["id"]] = files
        tasks[t["id"]] = {
            "question": t["question"],
            "sql": t["sql"],
            "gold": [reference(f, t["sql"])["rows"] for f in files],
            "models": {},
        }
    cache = {}
    for seed in SEEDS:
        folder = root / f"seed-{seed}"
        for file in sorted(folder.glob("*.jsonl")):
            scores = json.loads((folder / "scores" / (file.stem + "-score.json")).read_text())
            details = {d["id"]: d for d in scores["details"]}
            for row in map(json.loads, file.read_text().splitlines()):
                key = row["id"]
                d = details.pop(key)
                sql = unwrap(row["output"])
                lookup = (tuple(paths[key]), sql)
                if lookup not in cache:
                    cache[lookup] = execute(paths[key], sql) if d["kind"] == "sql" else [{}] * 4
                tasks[key]["models"][str(seed) + "-" + file.stem.removesuffix(f"-{seed}")] = {
                    "sql": sql,
                    "status": d["status"],
                    "results": cache[lookup],
                }
            if details:
                raise ValueError("Incomplete predictions")
    payload = json.dumps(data).replace("<", "\\u003c")
    out.write_text(Path(__file__).with_name("explore.html").read_text().replace("/*DATA*/null", payload))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("dev", "root", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("--columns", action="store_true")
    build(**vars(p.parse_args()))
