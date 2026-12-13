"""Track individual approvals gained and lost. Keep invalid answers separate."""

import json
import sys
from pathlib import Path

from ..score import read
from .confirm import panels
from .score import parse


def decisions(tasks, rows):
    if [r["id"] for r in rows] != ["direct/" + t["id"] for t in tasks]:
        raise ValueError("Unmatched review records")
    return [(parse(r, "evidence") or ("INVALID", ""))[0] for r in rows]


def transitions(tasks, before, after):
    result = {}
    for task, old, new in zip(tasks, before, after, strict=True):
        marks = task["marks"]
        kind = "supported" if marks == "PPP" else "failed" if "F" in marks else "unverified"
        result.setdefault(kind, {}).setdefault(old + "_" + new, []).append(task["id"])
    return result


def report(root):
    grouped = panels()
    tasks = [t for group in grouped.values() for t in group]
    folder = root / "confirm"
    before = decisions(tasks, read(folder / "base0.jsonl"))
    result = {}
    for seed, file in [("41", "selected0.jsonl"), ("73", "73/answers.jsonl"), ("107", "107/answers.jsonl")]:
        after = decisions(tasks, read(folder / file))
        rows = {"all": transitions(tasks, before, after)}
        offset = 0
        for name, group in grouped.items():
            end = offset + len(group)
            rows[name] = transitions(group, before[offset:end], after[offset:end])
            offset = end
        result[seed] = rows
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n")
