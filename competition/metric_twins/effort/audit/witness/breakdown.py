"""Separate repeat strings from changed SQL and count the contribution of each log."""

import json
import sys
from pathlib import Path

from .prospect import HERE, rename
from .transfer import FIXED, controls


def summarize(report):
    old = json.loads((HERE / "controls.json").read_text())["catalog"]
    previous = {(x["question"], rename(x["sql"]).strip()) for x in old}
    wrong = [x for x in report["catalog"] if x["reference"] == "wrong"]
    changed = {x["id"] for x in wrong if (x["question"], x["sql"].strip()) not in previous}
    hits = {k: set(v) for k, v in report["hits"].items()}
    caught = set.union(*(hits[k] for k in FIXED))
    restricted = {k: v & changed for k, v in hits.items()}
    unique = {k: sorted(hits[k] - set.union(*(hits[j] for j in FIXED if j != k))) for k in FIXED}
    return {
        "changed_sql": {
            "wrong": len(changed),
            "caught": len(changed & caught),
            "controls": {k: controls(restricted, k, len(changed & caught)) for k in ("random", "search")},
        },
        "only_caught_by": unique,
        "per_log": {k: len(hits[k]) for k in FIXED},
        "with_repeats": {
            "wrong": sum(len(x["arms"]) for x in wrong),
            "caught": sum(len(x["arms"]) for x in wrong if x["id"] in caught),
        },
        "missed_questions": [x["question"] for x in wrong if x["id"] not in caught],
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(json.loads(Path(sys.argv[1]).read_text())), indent=2) + "\n")
