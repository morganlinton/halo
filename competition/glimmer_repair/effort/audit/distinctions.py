"""Count pairs for which both runnable queries return the same rows on every log."""

import argparse
import json
import sys
import tempfile
from pathlib import Path

from ...evaluate import equivalent, execute, unwrap
from .report import answers, checked


def indistinguishable(left, right):
    return bool(left) and all(
        "rows" in a and "rows" in b and equivalent(a, b, False) for a, b in zip(left, right, strict=True)
    )


def audit(folder):
    report = {}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "new"
        tasks = checked(root)
        for mode in ("plain", "worked"):
            for path in sorted(folder.glob(mode + "-*.jsonl")):
                predictions = answers(tasks, path)
                same = []
                for a, b in zip(tasks[::2], tasks[1::2], strict=True):
                    paths = [root / f for f in a["fixtures"]]
                    if a["answers"] == b["answers"] or a["fixtures"] != b["fixtures"]:
                        raise ValueError("Invalid contrast")
                    if indistinguishable(*(execute(paths, unwrap(predictions[t["id"]])) for t in (a, b))):
                        same.append(a["pair"])
                report[path.stem] = same
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    sys.stdout.write(json.dumps(audit(parser.parse_args().folder), indent=2) + "\n")
