"""Summarize recorded runs and isolate the counting error without changing scores."""

import argparse
import json
import re
import sys
from pathlib import Path

from ..evaluate import score
from .grade import grade, load
from .wording import evaluate, variants

ARMS = ["base", *(f"{arm}-{seed}" for seed in (41, 42, 43) for arm in ("vanilla", "paired"))]


def hits(report):
    pairs = {}
    for row in report["details"]:
        pair = row["id"].split("/")[-1].rsplit("-", 1)[0]
        pairs[pair] = pairs.get(pair, True) and row["status"] == "correct"
    return {k for k, v in pairs.items() if v}


def diagnostic(dev, path):
    tasks, outputs = load(dev, path)
    edited = {k: re.sub(r"(?<=THEN )call_key|(?<=DISTINCT )call_key", "problem", v) for k, v in outputs.items()}
    return {
        "edited_queries": sum(outputs[k] != edited[k] for k in outputs),
        "after_manual_edit": score(dev, tasks, edited)["summary"],
    }


def report(dev, results):
    changed = variants(dev)
    runs = {}
    for arm in ARMS:
        primary = grade(dev, results / "original" / f"{arm}.jsonl")
        controls = evaluate(dev, changed, results / "wording" / f"{arm}.jsonl")
        a, b = hits(primary), hits(controls["alternate"])
        runs[arm] = {
            "original": primary["summary"],
            "alternate": controls["alternate"]["summary"],
            "both_phrasings": len(a & b),
            "explicit_cents": controls["cents"]["summary"],
        }
    return {"runs": runs, "diagnostic_only_paired_43": diagnostic(dev, results / "original/paired-43.jsonl")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dev", type=Path)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(report(args.dev, args.results), indent=2) + "\n")
