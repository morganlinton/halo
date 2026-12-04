import json
import sys
from pathlib import Path

from ...score import decide
from ..score import SEEDS, load, score_rows
from .build import rows

ARMS = ("previous", "balanced", "neither")
NAMES = ["base", *(f"{a}-{s}" for s in SEEDS for a in ARMS)]


def evaluate(path):
    data = list(rows())
    v = score_rows(path, data)
    pred = load(path, data)
    rejected = missed = 0
    for r in data:
        if r["id"].split("/")[3] != "1":
            continue
        code = decide(r, pred, "event", 0)[1]
        rejected += r["code"] == code == 0
        missed += r["code"] != 0 and code == 0
    return {**v, "rejected": rejected, "useful_rejected": missed}


def report(root):
    return {n: evaluate(root / f"{n}.jsonl") for n in NAMES}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2) + "\n")
