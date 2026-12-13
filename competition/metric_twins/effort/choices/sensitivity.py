"""Post hoc upper bound when a human can reinterpret related operation names."""

import argparse
import json
import sys
from pathlib import Path

from .build import generate
from .tools import index, target


def accepted(row, action, allow_randomized):
    expected = target(row)
    rates = {"RUN", "POOL", "OBSERVED"}
    if action == expected or {action, expected} <= rates:
        return True
    return allow_randomized and "randomized trial" in row["body"] and {action, expected} == {"OBSERVED", "EFFECT"}


def evaluate(root):
    data = dict(generate())["dev"]
    report = {}
    for arm in ("base", "ordinary", "contrast"):
        outputs = index(root / (arm + "-tools.jsonl"))
        counts = []
        for relaxed in (False, True):
            failed = {
                r["id"].rsplit("-", 1)[0]
                for r in data
                for tag in ("menu", "alt")
                if not accepted(r, outputs[tag + "/" + r["id"]].strip().upper(), relaxed)
            }
            counts.append(len(data) // 2 - len(failed))
        report[arm] = dict(zip(("pooled_aliases", "also_randomized_estimates"), counts, strict=True))
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("results", type=Path)
    sys.stdout.write(json.dumps(evaluate(p.parse_args().results), indent=2) + "\n")
