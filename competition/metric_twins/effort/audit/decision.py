"""Describe changes in the top set on the already scored workflow quiz."""

import argparse
import json
import math
import sys
import tempfile
from collections import Counter
from pathlib import Path

from ..replay import build
from ..reserved import prepare
from .report import HELD, HERE


def winners(rows, keys, low):
    values = {}
    for row in rows:
        if len(row) != 3 or not all(isinstance(v, str) for v in row[:2]):
            return None
        key = tuple(row[:2])
        value = row[2]
        if key in values or (value is not None and (not isinstance(value, (int, float)) or not math.isfinite(value))):
            return None
        values[key] = value
    if set(values) != keys:
        return None
    scores = [v for v in values.values() if v is not None]
    if not scores:
        return set()
    best = (min if low else max)(scores)
    return {k for k, v in values.items() if v == best}


def classify(gold, actual, low):
    keys = {tuple(r[:2]) for r in gold}
    truth = winners(gold, keys, low)
    if truth is None:
        raise ValueError("Malformed reference")
    picked = winners(actual.get("rows", []), keys, low)
    if picked is None:
        return "unusable"
    if picked == truth:
        return "exact"
    if picked & truth:
        return "tie changed"
    if not picked or not truth:
        return "availability changed"
    return "disjoint"


def audit(output, extra=None):
    files = [HELD / (name + ".jsonl") for name in ["base", *json.loads((HELD / "weights.json").read_text())]]
    if extra:
        files.extend(sorted(extra.glob("original-worked-*.jsonl")))
        files.append(extra / "repeat-fresh-answers.jsonl")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "quiz"
        prepare(root)
        pairs = build(root, files, Path(tmp) / "unused.html", "test")
    totals = {path.stem: Counter() for path in files}
    for pair, questions in pairs.items():
        for q in questions.values():
            for name, model in q["models"].items():
                for log, result in model["results"].items():
                    kind = classify(q["logs"][log]["gold"], result["actual"], pair.endswith("-cost"))
                    result["decision"] = kind
                    totals[name][kind] += 1
    if any(sum(c.values()) != 192 for c in totals.values()):
        raise ValueError("Incomplete comparison")
    data = json.dumps({"pairs": pairs, "totals": totals}, ensure_ascii=False).replace("<", r"\u003c")
    output.write_text((HERE / "dashboard.html").read_text().replace("/*DATA*/", data))
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--extra", type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(audit(args.output, args.extra), indent=2) + "\n")
