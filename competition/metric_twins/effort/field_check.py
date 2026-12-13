"""Exploratory alternate wording with exactly the existing field descriptions."""

import argparse
import json
import sys
from pathlib import Path

from ..generate import dump_rows
from ..questions import messages
from .grade import rows
from .key_mix import GLOSSARY, cohorts
from .key_report import measure, verify, verify_prompts


def alternate(dev):
    groups = cohorts(dev)
    verify_prompts(groups)
    return [
        dict(t, schema=t["schema"] + " " + GLOSSARY[t["schema_family"]])
        for t in groups["wording"]
        if t["id"].startswith("alternate/")
    ]


def compare(dev, original, path):
    tasks = alternate(dev)
    report = measure(dev, tasks, verify(tasks, rows(path)))
    before = set(original["robust"])
    after = set(original["glossary"]["pairs"]) & set(report["pairs"])
    return {
        "both_with_definitions": sorted(after),
        "gained": sorted(after - before),
        "lost": sorted(before - after),
        "alternate_with_definitions": report,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dev", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--export", type=Path)
    action.add_argument("--predictions", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if args.export:
        dump_rows(args.export, [{"id": t["id"], "messages": messages(t)} for t in alternate(args.dev)])
    else:
        if not args.report:
            parser.error("Provide the original key report")
        runs = json.loads(args.report.read_text())["runs"]
        result = {name: compare(args.dev, run, args.predictions / f"{name}.jsonl") for name, run in runs.items()}
        sys.stdout.write(json.dumps(result, indent=2) + "\n")
