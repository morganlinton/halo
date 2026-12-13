"""Audit external sign-offs, including malformed replies and absent predictions."""

import argparse
import gzip
import json
import sys
from collections import Counter

from ..sources.generate import MODELS
from .review import audit, plans
from .world import ROOT, sessions


def summarize(name):
    with gzip.open(ROOT / "external_results" / (name + ".jsonl.gz"), "rt") as stream:
        rows = list(map(json.loads, stream))
    mixed = name == "mixed"
    installs = ("01", "10") if mixed else ("00",)
    keys = sorted({k.split("/")[0] for k in sessions("dev")})
    expected = {
        (f"{k}/{side}/{install}", model) for k in keys for side in (0, 1) for install in installs for model in MODELS
    }
    if {(r["case"], r["model"]) for r in rows} != expected or any(
        r["limit"] != (4096 if name == "short" else 16384) for r in rows
    ):
        raise ValueError("Unexpected coverage or generation limit")
    result = {
        "responses": len(rows),
        "tokens": sum(r["usage"]["total_tokens"] for r in rows),
        "finish": dict(Counter(r["finish"] for r in rows)),
        "reviewers": {},
    }
    for label, trace in [
        ("guided_base", "base/guideddev"),
        ("plan503", "plan1-503/dev"),
        ("compare503", "compare1-503/dev"),
    ]:
        scores = audit(rows, plans(ROOT / "results" / (trace + ".jsonl.gz")))
        totals = Counter()
        for counts in scores.values():
            totals.update(counts)
        result["reviewers"][label] = {"models": scores, "totals": dict(totals)}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=("short", "long", "mixed"))
    args = parser.parse_args()
    sys.stdout.write(json.dumps(summarize(args.name), sort_keys=True, indent=2) + "\n")
