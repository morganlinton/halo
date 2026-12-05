"""Test archived SQL against typed four-call designs without model access."""

import argparse
import json
import random
import sqlite3
import sys
import tempfile
from collections import Counter
from contextlib import closing
from pathlib import Path

from ....evaluate import equivalent, execute, reference, unwrap
from ..quiz import DDL, cases
from ..report import HELD, HERE, answers, checked

KEYS = (("A", 1), ("A", 2), ("A", 3), ("B", 1))
MODELS = ("Cedar", "Pine")
EFFORT = ("low", "high")


def validate(data):
    if type(data) is not list or len(data) != 4:
        raise ValueError("Expected four rows")
    for row in data:
        if type(row) is not list or len(row) != 6:
            raise ValueError("Expected six values")
        a, b, e, p, r, c = row
        if (
            a not in MODELS
            or b not in MODELS
            or e not in EFFORT
            or any(type(v) is not int for v in (p, r, c))
            or p not in (0, 1)
            or r not in (0, 1)
            or not 1 <= c <= 60
        ):
            raise ValueError("Out-of-domain value")
    return [(*key, *row) for key, row in zip(KEYS, data, strict=True)]


def draw(rng):
    return [
        [
            rng.choice(MODELS),
            rng.choice(MODELS),
            rng.choice(EFFORT),
            rng.randrange(2),
            rng.randrange(2),
            rng.randint(1, 60),
        ]
        for _ in KEYS
    ]


def targets(data):
    return list(cases(validate(data), {"A"}))


def separates(data):
    t = targets(data)
    return sum(a["expected"] != b["expected"] for a, b in zip(t[::2], t[1::2], strict=True))


def designs(folder):
    for i in range(32):
        rng = random.Random(f"witness-v1/{i}")
        pool = [draw(rng) for _ in range(64)]
        yield f"random/{i}", pool[0]
        yield f"search/{i}", max(pool, key=separates)
    for p in sorted(folder.glob("*.json")):
        if p.stat().st_size > 4096:
            raise ValueError("Oversized design")
        yield "designer/" + p.stem, json.loads(p.read_text())


def materialize(path, data):
    with closing(sqlite3.connect(path)) as db:
        db.executescript(DDL)
        db.executemany("INSERT INTO calls VALUES(?,?,?,?,?,?,?,?)", validate(data))
        db.executemany("INSERT INTO labels VALUES(?,?)", [("A", "bug"), ("A", "urgent"), ("B", "feature")])
        db.commit()
    gold = {}
    for t in targets(data):
        result = reference(path, t["sql"])
        if result["rows"] != [[t["expected"]]]:
            raise ValueError(f"Oracle mismatch for {t['id']}")
        gold[t["id"]] = result
    return gold


def inventory(tasks):
    counts = Counter()
    for mode in ("plain", "worked"):
        for name in [
            "base",
            *json.loads((HELD / "weights.json").read_text()),
            *(f"shuffled-{i}" for i in (41, 42, 43)),
        ]:
            folder = HERE / ("control" if name.startswith("shuffled") else "results")
            for key, sql in answers(tasks, folder / f"{mode}-{name}.jsonl").items():
                counts[key, unwrap(sql)] += 1
    return counts


def run(folder):
    if not folder.is_dir():
        raise ValueError("Missing design directory")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        tasks = checked(root / "original")
        originals = [root / "original" / f for f in tasks[0]["fixtures"]]
        baseline = {t["id"]: [reference(p, t["sql"]) for p in originals] for t in tasks}
        paths = []
        gold = []
        reports = {}
        for label, data in designs(folder):
            path = root / f"{len(paths)}.sqlite"
            gold.append(materialize(path, data))
            paths.append(path)
            reports[label] = {
                "rows": data,
                "separated": separates(data),
                "distinct": Counter(),
                "repeated": Counter(),
                "caught_ids": [],
                "new_ids": [],
            }
        catalog = []
        for (key, sql), count in sorted(inventory(tasks).items()):
            original = execute(originals, sql)
            status = (
                "invalid"
                if any("error" in x for x in original)
                else "passed"
                if all(equivalent(x, y, False) for x, y in zip(original, baseline[key], strict=True))
                else "wrong"
            )
            catalog.append({"question": key, "sql": sql, "copies": count, "original": status})
            if status == "invalid":
                continue
            results = []
            for i in range(0, len(paths), 8):
                results.extend(execute(paths[i : i + 8], sql))
            for report, result, expected in zip(reports.values(), results, gold, strict=True):
                if "error" in result:
                    outcome = status + "_execution_failure"
                elif equivalent(result, expected[key], False):
                    outcome = status + "_matches"
                else:
                    outcome = "caught" if status == "wrong" else "new"
                    report[outcome + "_ids"].append(len(catalog) - 1)
                report["distinct"][outcome] += 1
                report["repeated"][outcome] += count
        summary = {}
        for group in ("random", "search"):
            arms = [v for k, v in reports.items() if k.startswith(group + "/")]
            summary[group] = {}
            for metric in ("separated", "caught", "new", "wrong_execution_failure", "passed_execution_failure"):
                values = [v[metric] if metric == "separated" else v["distinct"][metric] for v in arms]
                summary[group][metric] = {"mean": sum(values) / len(values), "min": min(values), "max": max(values)}
        return {
            "distinct": Counter(x["original"] for x in catalog),
            "repeated": {
                k: sum(x["copies"] for x in catalog if x["original"] == k) for k in ("invalid", "passed", "wrong")
            },
            "controls": summary,
            "designs": reports,
            "catalog": catalog,
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    sys.stdout.write(json.dumps(run(parser.parse_args().folder), indent=2) + "\n")
