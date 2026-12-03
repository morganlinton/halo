"""Count whole-purchase errors that answer the item-only question on every fixture."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from ..evaluate import cohort, grade
from ..spending import fingerprint

HERE = Path(__file__).resolve().parent.parent / "wording_pilot"


def audit(quiz):
    if fingerprint(quiz, "test") != json.loads((HERE / "seal.json").read_text())["test"]:
        raise ValueError("Quiz differs from the scored experiment")
    tasks = cohort(quiz, "test")
    twins = {w["id"]: i for i, w in zip(tasks[::2], tasks[1::2], strict=True) if w["pair"] == i["pair"]}
    if len(twins) != 24:
        raise ValueError("Incomplete quiz pairs")
    models = ["base", *(f"balanced_new-{arm}-{seed}" for seed in (41, 42, 43) for arm in ("vanilla", "paired"))]
    summary = {}
    for model in models:
        results = HERE / "results"
        outputs = {r["id"]: r["output"] for r in map(json.loads, (results / f"{model}.jsonl").read_text().splitlines())}
        report = json.loads((results / f"{model}-score.json").read_text())
        statuses = {r["id"]: r["status"] for r in report["details"]}
        failures = [key for key in twins if statuses[key] == "wrong_result"]
        matched = [key for key in failures if grade(quiz, twins[key], outputs[key])[0] == "correct"]
        correct = {key for key in twins if statuses[key] == "correct"}
        if model == "base":
            base = correct
        gained = sorted(correct - base)
        summary[model] = {
            "whole_correct": len(correct),
            "wrong_number": len(failures),
            "matches_item_only_on_every_fixture": matched,
            "gained_since_base": gained,
            "lost_since_base": sorted(base - correct),
            "gained_by_layout": Counter(twins[k]["schema_family"] for k in gained),
            "gained_by_product": Counter(twins[k]["contract"]["product"] for k in gained),
        }
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("quiz", type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(audit(args.quiz), indent=2) + "\n")
