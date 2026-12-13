"""Recompute development summaries and the locked comparison from archived replies."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from . import catch, holdout, live, probe, regression
from .check_receipts import parse
from .score import grade, read


def binary(tasks, rows, mode):
    expected = {t["id"]: t for t in tasks}
    subset = [r for r in rows if r["id"].startswith(mode + "/")]
    if Counter(r["id"] for r in subset) != Counter(mode + "/" + k for k in expected):
        raise ValueError("Incomplete binary predictions")
    pairs = defaultdict(list)
    matrix = defaultdict(Counter)
    for r in subset:
        task = expected[r["id"].split("/")[1]]
        answer = r["output"].strip().upper()
        if answer not in ("CAUGHT", "MISSED") or not r["found"] or r["capped"]:
            answer = "INVALID"
        matrix[task["label"]][answer] += 1
        pairs[task["group"]].append(answer == task["label"])
    return {
        "matrix": matrix,
        "correct": sum(sum(v) for v in pairs.values()),
        "complete": sorted(k for k, v in pairs.items() if all(v)),
        "tokens": sum(r["tokens"] for r in subset),
        "capped": sum(r["capped"] for r in subset),
        "false_approval": matrix["MISSED"]["CAUGHT"],
        "missed_approval": len(pairs) - matrix["CAUGHT"]["CAUGHT"],
        "invalid": sum(v["INVALID"] for v in matrix.values()),
    }


def compare(base, trained):
    a, b = base["free"], trained["free"]
    wins = sorted(set(b["complete"]) - set(a["complete"]))
    losses = sorted(set(a["complete"]) - set(b["complete"]))

    def wrong(r):
        return r["requests"] - r["correct"] - r["invalid"]

    checks = {
        "four_more_complete": len(wins) - len(losses) >= 4,
        "three_fewer_false_approvals": a["false_approval"] - b["false_approval"] >= 3,
        "preserve_genuine": b["missed_approval"] <= a["missed_approval"] + 1,
        "fewer_wrong_verdicts": wrong(b) < wrong(a),
    }
    return {
        "gained": wins,
        "lost": losses,
        "criteria": checks,
        "meets_rule": all(checks.values()),
        "matches_best_base_complete": len(b["complete"]) >= max(len(x["complete"]) for x in base.values()),
    }


def report(folder, development_only):
    sets = {
        "probe": probe.probe(),
        "live": live.development(),
        "red": regression.development(),
        "catch": catch.development(),
    }
    if not development_only:
        quiz = holdout.quiz()
        for r in quiz:
            if parse(r["messages"][0]["content"]) != (r["label"], r["proof"]):
                raise ValueError("Receipt mismatch")
        sets.update(original=quiz, trained=quiz)
    result = {}
    for name, tasks in sets.items():
        rows = read(folder / (name + ".jsonl"))
        if len(rows) != 2 * len(tasks):
            raise ValueError(name)
        fn = binary if name == "catch" else grade
        result[name] = {mode: fn(tasks, rows, mode) for mode in ("direct", "free")}
        if any(v.get("missing", 0) for v in result[name].values()):
            raise ValueError(name)
    if not development_only:
        result["decision"] = compare(result["original"], result["trained"])
    return result


if __name__ == "__main__":
    sys.stdout.write(
        json.dumps(report(Path(sys.argv[1]), "--development" in sys.argv[2:]), indent=2, sort_keys=True) + "\n"
    )
