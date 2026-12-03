"""Exploratory decision audit of frozen SQL. No training or model calls."""

import json
import sys
import tempfile
from collections import Counter, defaultdict
from math import isfinite
from pathlib import Path

from ...evaluate import equivalent, execute, reference, unwrap
from ..comparison import RUNS
from ..grade import load
from ..reserved import prepare
from ..workflows import HERE, TOPICS, oracle, write_db

# Each entry is the first passing attempt for one ticket. Zero means three failures.
FAST = (1, 1, 1, 1, 1, 0)
SLOW = (3, 3, 3, 3, 3, 0)
OTHER = (1, 1, 1, 1, 0, 0)
CASES = {
    "aligned": (OTHER, FAST),
    "reversal": (OTHER, SLOW),
    "mirrored": (SLOW, OTHER),
    "tie": (OTHER, OTHER),
    "zero": ((0,) * 6, OTHER),
}


def history(repo, arms):
    events = []
    for effort, tickets in zip(("low", "high"), arms, strict=True):
        for issue, first in enumerate(tickets):
            for n in range(1, (first or 3) + 1):
                passed = int(n == first)
                events.append((repo, "Finch", effort, f"ticket-{issue}", n, passed, passed, 10))
    return events


def winners(rows):
    values = {}
    for model, effort, value in rows:
        if model != "Finch" or effort in values or not isinstance(value, (int, float)) or not isfinite(value):
            return None
        values[effort] = value
    if set(values) != {"low", "high"}:
        return None
    return {k for k, v in values.items() if v == max(values.values())}


def decision(actual, gold):
    if actual.get("columns") != 3:
        return "unusable"
    got, expected = winners(actual["rows"]), winners(gold)
    if not got:
        return "unusable"
    if got == expected:
        return "correct"
    if len(got) == 2:
        return "false_tie"
    return "missed_tie" if len(expected) == 2 else "wrong_winner"


def fixtures(root, task):
    repo = task["contract"]["repository"]
    folder = root / task["id"]
    folder.mkdir()
    paths, answers = [], []
    for label, arms in CASES.items():
        events = history(repo, arms) + history(repo + "-archive", (FAST, FAST))
        path = folder / (label + ".sqlite")
        write_db(path, task["schema_family"], events)
        gold = oracle(events, repo, TOPICS.index("rate"), int(task["id"][-1]))
        if sorted(reference(path, task["sql"])["rows"]) != gold:
            raise ValueError("Reference disagrees with event arithmetic")
        paths.append(path)
        answers.append(gold)
    return paths, answers


def audit(root):
    quiz = root / "quiz"
    prepare(quiz)
    cache, report = {}, {}
    for run in RUNS:
        if "-repeat-" in run:
            continue
        tasks, predictions = load(quiz, HERE / "held_out" / (run + ".jsonl"), "test")
        pairs, counts, misses = defaultdict(list), Counter(), []
        for task in tasks:
            if task["topic"] != "rate":
                continue
            key = task["id"]
            if key not in cache:
                cache[key] = fixtures(root, task)
            paths, answers = cache[key]
            results = execute(paths, unwrap(predictions[key]))
            for case, actual, gold in zip(CASES, results, answers, strict=True):
                status = decision(actual, gold)
                exact = "rows" in actual and equivalent(actual, {"columns": 3, "rows": gold}, False)
                counts[status] += 1
                pairs[task["pair"]].append((status == "correct", exact))
                if not exact:
                    misses.append({"id": key, "case": case, "decision": status, "actual": actual, "expected": gold})
        report[run] = {
            "pairs": len(pairs),
            "both_rankings_always_right": sum(all(a for a, _ in checks) for checks in pairs.values()),
            "both_values_always_right": sum(all(b for _, b in checks) for checks in pairs.values()),
            "decisions": dict(counts),
            "misses": misses,
        }
    return report


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        sys.stdout.write(json.dumps(audit(Path(tmp)), indent=2) + "\n")
