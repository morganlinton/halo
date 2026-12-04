"""Exploratory error breakdown. Never repair a prediction in the primary score."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from .score import grade, parse, read


def audit(data, outputs):
    grade(data, outputs)
    lookup = {x["id"]: parse(x["output"]) for x in outputs}
    counts = Counter()
    for row in data:
        expected = parse(row["answer"])
        got = lookup[row["id"]]
        counts["reported_" + (got[0] if got else "invalid")] += 1
        if len(expected) == 1:
            counts["evidence_needed"] += 1
            counts["requested_right_evidence"] += got == expected
            continue
        if row["family"] == "budget" and -1 in expected[1:]:
            counts["one_unaffordable"] += 1
            if got and got[0] in ("A", "B"):
                counts["recommended_unaffordable"] += expected[1 if got[0] == "A" else 2] == -1
        if len(got) != 3:
            continue
        choice, a, b = got
        implied = "A" if a > b else "B" if b > a else "T"
        counts["numeric_on_answerable"] += 1
        counts["choice_conflicts_with_displayed_scores"] += choice != implied
        counts["both_numbers_correct"] += got[1:] == expected[1:]
    return counts


def paired(data, left, right):
    def passing(outputs):
        grade(data, outputs)
        answers = {x["id"]: parse(x["output"]) for x in outputs}
        failed = {r["id"].rsplit("-", 1)[0] for r in data if answers[r["id"]] != parse(r["answer"])}
        return {r["id"].rsplit("-", 1)[0] for r in data} - failed

    a, b = passing(left), passing(right)
    return {
        "left_only": sorted(a - b),
        "right_only": sorted(b - a),
        "both": sorted(a & b),
        "neither_count": len(data) // 2 - len(a | b),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("gold", type=Path)
    p.add_argument("results", type=Path)
    args = p.parse_args()
    data = read(args.gold)
    outputs = {f.stem: read(f) for f in sorted(args.results.glob("*.jsonl"))}
    report = {k: audit(data, v) for k, v in outputs.items()}
    for a, b in [("ordinary", "contrast"), ("ordinary-examples", "contrast-examples"), ("strong", "examples")]:
        report[a + " vs " + b] = paired(data, outputs[a], outputs[b])
    sys.stdout.write(json.dumps(report, indent=2) + "\n")
