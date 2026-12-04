"""Score all four decisions per case. Keep each training seed separate."""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from .build import batches, encode, evaluation

LABELS = ("D", "E", "S", "M")
ARMS = ("ordinary", "shuffled", "paired")
SEEDS = (41, 42, 43)


def action(value):
    x = value.strip().upper()
    return x if x in LABELS else "?"


def read(path):
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    values = {x["id"]: x["output"] for x in rows}
    if len(values) != len(rows):
        raise ValueError("Duplicate prediction ID")
    return values


def score(outputs):
    gold = evaluation()
    if set(outputs) != {x["id"] for x in gold}:
        raise ValueError("Missing or unexpected prediction ID")
    counts = Counter()
    confusion = defaultdict(Counter)
    cases = defaultdict(list)
    for row in gold:
        expected = row["answer"]
        got = action(outputs[row["id"]])
        confusion[expected][got] += 1
        counts["correct"] += expected == got
        counts["invalid"] += got == "?"
        counts["unsupported_estimate"] += expected in ("S", "M") and got == "E"
        counts["unnecessary_request"] += expected in ("D", "E") and got in ("S", "M")
        counts["right_request"] += expected in ("S", "M") and got == expected
        cases[row["id"].split("/")[0]].append(expected == got)
    passed = sorted(name for name, flags in cases.items() if all(flags))
    counts["robust"] = len(passed)
    return {"counts": dict(counts), "passed": passed, "confusion": dict(confusion)}


def spark_import(folder, output):
    rows = []
    for i, group in enumerate(batches(evaluation()), 1):
        lines = [line.strip() for line in (folder / f"spark-{i}.txt").read_text().splitlines() if line.strip()]
        if len(lines) != len(group):
            raise ValueError("Expected one line per case")
        for j, (row, line) in enumerate(zip(group, lines, strict=True), 1):
            match = re.fullmatch(r"(\d+)[.) :]\s*(.+)", line)
            if not match or int(match[1]) != j:
                raise ValueError("Ambiguous numbering")
            rows.append({"id": row["id"], "output": match[2]})
    with output.open("xb") as f:
        f.write(encode(rows))


def report(root):
    names = ["base"] + [f"{arm}-{seed}" for seed in SEEDS for arm in ARMS]
    if (root / "spark.jsonl").exists():
        names.append("spark")
    runs = {name: score(read(root / (name + ".jsonl"))) for name in names}
    diffs = [runs[f"paired-{s}"]["counts"]["robust"] - runs[f"shuffled-{s}"]["counts"]["robust"] for s in SEEDS]
    return {"runs": runs, "paired_minus_shuffled": diffs, "mean_difference": sum(diffs) / len(diffs)}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--import-spark", type=Path)
    a = p.parse_args()
    if a.import_spark:
        spark_import(a.import_spark, a.root / "spark.jsonl")
    sys.stdout.write(json.dumps(report(a.root), indent=2) + "\n")
