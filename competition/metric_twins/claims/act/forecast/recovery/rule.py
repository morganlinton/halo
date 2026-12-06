"""Post-hoc control. Retry in the tool layer and resume the ordinary agent's cached clean trajectory."""

import gzip
import json
import sys
from collections import Counter, defaultdict

from ..scale.world import normalize
from .world import ROOT, SEEDS, sessions


def replay(path):
    clean = defaultdict(list)
    with gzip.open(path, "rt") as stream:
        for row in map(json.loads, stream):
            if row["id"].endswith("/online"):
                clean[row["id"]].append(row)
    totals = defaultdict(Counter)
    for key, e in sessions().items():
        rows = clean[key.rsplit("/", 1)[0] + "/online"]
        if not rows:
            raise ValueError("Missing clean record")
        counts = totals[e.mode]
        counts["attempts"] += 1
        if normalize(rows[0]["action"]) != "PROBE":
            counts["unavailable"] += 1
            continue
        e.step(rows[0]["action"])
        if e.observed is None:
            e.step("PROBE")
        if e.observed is None:
            e.step("BLOCKED")
        else:
            if e.history[-1][1] != rows[0]["feedback"]:
                raise ValueError("Clean observation changed")
            for row in rows[1:]:
                if len(e.history) == 7:
                    break
                e.step(row["action"])
                if e.history[-1][1] != row["feedback"]:
                    raise ValueError("Cached action no longer matches")
        counts.update(e.score())
    return dict(totals)


def summarize():
    return {str(seed): replay(ROOT / "results" / f"ordinary-{seed}" / "actions.jsonl.gz") for seed in SEEDS}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), sort_keys=True, indent=2) + "\n")
