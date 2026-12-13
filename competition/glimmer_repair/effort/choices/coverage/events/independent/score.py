import json
import math
import sys
from pathlib import Path

from ..blind import key
from ..score import decide, measure
from .build import rows

ARMS = ("visible", "hidden", "reversed")
SEEDS = (41, 42, 43)
NAMES = ["base", *(f"{a}-{s}" for s in SEEDS for a in ARMS)]


def load(path, data):
    raw = {}
    for line in path.read_text().splitlines():
        v = json.loads(line)
        if v["id"] in raw or not all(math.isfinite(v[k]) for k in "ABCD"):
            raise ValueError(v["id"])
        raw[v["id"]] = v
    if raw.keys() != {key(r, False) for r in data}:
        raise ValueError("Wrong prediction inventory")
    return {"event/" + r["id"]: raw[key(r, False)] for r in data}


def evaluate(path):
    return score_rows(path, list(rows()))


def score_rows(path, data):
    pred = load(path, data)
    result = measure(pred, "event", 0, data)
    result["named"] //= 2
    labels = {}
    for r in data:
        _, domain, view, side, field = r["id"].split("/")
        if side != "1":
            continue
        code = decide(r, pred, "event", 0)[1]
        labels.setdefault((domain, field), []).append(3 - code if view == "1" and code in (1, 2) else code)
    result["order_disagreements"] = sum(a != b for a, b in labels.values())
    return result


def report(root):
    return {n: evaluate(root / f"{n}.jsonl") for n in NAMES}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2) + "\n")
