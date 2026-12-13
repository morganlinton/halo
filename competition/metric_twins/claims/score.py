"""Strict verdicts, with missing outputs counted against the full denominator."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from .probe import LABELS


def read(path):
    return [json.loads(x) for x in Path(path).read_text().splitlines()]


def grade(tasks, predictions, mode):
    expected = {t["id"]: t for t in tasks}
    if len(expected) != len(tasks):
        raise ValueError("duplicate question")
    seen = {}
    for r in predictions:
        channel, key = r["id"].split("/", 1)
        if channel not in ("direct", "free") or key not in expected:
            raise ValueError(r["id"])
        if channel != mode:
            continue
        if key in seen:
            raise ValueError(key)
        seen[key] = r
    matrix = {k: Counter() for k in LABELS}
    groups = defaultdict(dict)
    failures = []
    by_kind = defaultdict(Counter)
    for key, t in expected.items():
        pred = seen.get(key, {})
        guess = pred.get("output", "").strip().upper()
        if guess not in LABELS or pred.get("capped") or not pred.get("found"):
            guess = "INVALID"
        truth = t["label"]
        matrix[truth][guess] += 1
        group = groups[t["group"]]
        if truth in group:
            raise ValueError(t["group"])
        group[truth] = guess == truth
        by_kind[t["kind"]]["total"] += 1
        by_kind[t["kind"]]["correct"] += int(guess == truth)
        if guess != truth:
            failures.append([key, truth, guess])
    if not groups or any(set(g) != set(LABELS) for g in groups.values()):
        raise ValueError("incomplete group")
    return {
        "requests": len(tasks),
        "correct": len(tasks) - len(failures),
        "groups": len(groups),
        "complete": sorted(k for k, g in groups.items() if all(g.values())),
        "false_approval": sum(matrix[k]["VERIFIED"] for k in LABELS[1:]),
        "missed_approval": len(groups) - matrix["VERIFIED"]["VERIFIED"],
        "invalid": sum(m["INVALID"] for m in matrix.values()),
        "missing": len(tasks) - len(seen),
        "capped": sum(r["capped"] for r in seen.values()),
        "tokens": sum(r["tokens"] for r in seen.values()),
        "matrix": matrix,
        "by_kind": by_kind,
        "errors": failures,
    }


if __name__ == "__main__":
    tasks, predictions = map(read, sys.argv[1:3])
    sys.stdout.write(
        json.dumps({m: grade(tasks, predictions, m) for m in ("direct", "free")}, indent=2, sort_keys=True) + "\n"
    )
