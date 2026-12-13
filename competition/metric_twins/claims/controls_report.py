"""How often did the saved adapter give each verdict outside the locked quiz?"""

import json
import sys
from collections import Counter
from pathlib import Path

from .diagnose import controls
from .score import grade, read


def report(folder):
    tasks = controls()
    result = {}
    for model in ("base", "trained"):
        rows = read(folder / ("controls" + model + ".jsonl"))
        if len(rows) != len(tasks) or grade(tasks, rows, "direct")["missing"]:
            raise ValueError("Incomplete controls")
        result[model] = {}
        for kind in sorted({r["kind"] for r in tasks}):
            subset = [t for t in tasks if t["kind"] == kind]
            ids = {"direct/" + t["id"] for t in subset}
            replies = [r for r in rows if r["id"] in ids]
            result[model][kind] = {
                **grade(subset, replies, "direct"),
                "replies": Counter(r["output"] for r in replies),
            }
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), sort_keys=True, indent=2) + "\n")
