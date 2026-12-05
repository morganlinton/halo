"""Score the verdict separately from the two checkable observations."""

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from ..score import read
from .data import build


def parse(r):
    if r["capped"] or not r["found"]:
        return None
    match = re.fullmatch(r"(-?[0-9]{1,12})\s+(-?[0-9]{1,12})\s+(CAUGHT|MISSED)", r["output"].strip().upper())
    return (int(match[1]), int(match[2]), match[3]) if match else None


def score(tasks, rows, mode):
    keys = {r["id"]: r for r in tasks}
    cohort = [r for r in rows if r["id"].startswith(mode + "/")]
    if Counter(r["id"] for r in cohort) != Counter(mode + "/" + k for k in keys):
        raise ValueError("Incomplete cohort")
    counts = Counter(
        dict.fromkeys(
            (
                "correct",
                "verdict",
                "values",
                "false_approval",
                "missed_approval",
                "invalid",
                "capped",
                "right_verdict_wrong_values",
                "tokens",
            ),
            0,
        )
    )
    groups = defaultdict(list)
    errors = []
    for r in cohort:
        t = keys[r["id"].split("/")[1]]
        v = parse(r)
        verdict = v[-1] if v else "INVALID"
        right = verdict == t["label"]
        values = v is not None and v[:2] == (t["old"], t["new"])
        groups[t["group"]].append((right, values))
        counts.update(
            correct=int(right and values),
            verdict=int(right),
            values=int(values),
            false_approval=int(t["label"] == "MISSED" and verdict == "CAUGHT"),
            missed_approval=int(t["label"] == "CAUGHT" and not right),
            invalid=int(v is None),
            capped=int(r["capped"]),
            right_verdict_wrong_values=int(right and not values),
            tokens=r["tokens"],
        )
        if not (right and values):
            errors.append(t["id"])
    return {
        **counts,
        "complete": sorted(k for k, v in groups.items() if all(a and b for a, b in v)),
        "verdict_pairs": sorted(k for k, v in groups.items() if all(a for a, _ in v)),
        "errors": errors,
    }


def report(folder):
    tasks = build(False)
    results = {}
    for name in ("base", "trained"):
        rows = read(folder / (name + ".jsonl"))
        if len(rows) != 2 * len(tasks):
            raise ValueError(name)
        results[name] = {m: score(tasks, rows, m) for m in ("direct", "free")}
    return results


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), sort_keys=True, indent=2) + "\n")
