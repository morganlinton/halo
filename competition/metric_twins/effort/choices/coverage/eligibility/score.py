import json
import math
import re
import sys
from pathlib import Path

from ..score import score
from .build import cases


def words(s):
    return set(re.findall("[a-z]+", s.lower())) - {"the", "a", "to", "on", "and", "of", "was", "in", "under", "before"}


def evaluate(path=None):
    rows = list(cases())
    votes = {}
    if path:
        for line in path.read_text().splitlines():
            r = json.loads(line)
            if r["id"] in votes or not all(math.isfinite(r[k]) for k in ("yes", "no")):
                raise ValueError(r["id"])
            votes[r["id"]] = r["yes"] > r["no"]
    pred = {}
    for row in rows:
        chosen = []
        for k, v in row["feeds"].items():
            keep = votes.pop(row["id"] + "/" + k) if path else words(row["goal"]) & words(v["field"])
            if keep:
                chosen.append(k)
        pred[row["id"]] = " ".join(chosen) or "NONE"
    if votes:
        raise ValueError("Extra predictions")
    return score("sources", pred, rows)


def report(root):
    names = ["base"] + [f"{arm}-{seed}" for seed in (41, 42, 43) for arm in ("ordinary", "matched", "shuffled")]
    return {"overlap": evaluate(), **{name: evaluate(root / f"{name}.jsonl") for name in names}}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2) + "\n")
