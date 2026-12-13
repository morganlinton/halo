"""Score the frozen delivery challenge and the structured Git check."""

import json
import sys
from pathlib import Path

from .data import target
from .delivery import VARIANTS, delivery
from .git_check import transcript
from .score import compare, grade


def report(folder, tasks=None):
    if tasks is None:
        tasks = delivery()
    slices = {k: [t for t in tasks if t["kind"] == k] for k in VARIANTS}
    result = compare(folder, tasks, slices)
    del result["promising"]
    for comp in result["comparisons"].values():
        del comp["passes"]
    checks = [
        {
            "id": "direct/" + t["id"],
            "output": target(transcript(t["text"]), "evidence"),
            "found": True,
            "capped": False,
            "tokens": 0,
        }
        for t in tasks
    ]
    result["structured_check"] = grade(tasks, checks, "evidence", "direct")
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n")
