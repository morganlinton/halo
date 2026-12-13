"""Exploratory matched-layout diagnostics and an offline replay of the two mirrored logs."""

import argparse
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

from ...evaluate import equivalent, execute, reference, unwrap
from ..grade import rows
from ..key_report import verify
from .compare import HERE, RUNS
from .probe import build


def inspect(root, predictions):
    tasks = rows(root / "tasks.jsonl")
    gold = {t["id"]: [reference(root / f, t["sql"]) for f in t["fixtures"]] for t in tasks}
    report, examples = {}, {}
    for label in RUNS:
        outputs = verify(tasks, rows(predictions / (label + ".jsonl")))
        passed, copied, examples[label] = {}, [], {}
        for task in tasks:
            key = task["id"]
            other = key[:-1] + str(1 - int(key[-1]))
            actual = execute([root / f for f in task["fixtures"]], unwrap(outputs[key]))

            def matches(expected, results=actual):
                return all("rows" in a and equivalent(a, b, False) for a, b in zip(results, expected, strict=True))

            passed[key] = matches(gold[key])
            if not passed[key] and matches(gold[other]):
                copied.append(key)
            if "-unit-" in key or key.endswith("repeatability-1"):
                examples[label][key] = {
                    "question": task["question"],
                    "sql": outputs[key],
                    "schema": task["schema"],
                    "logs": actual[:2],
                    "all_four": passed[key],
                }
        counts = Counter()
        for key in passed:
            if key.startswith("long-"):
                a, b = passed[key], passed[key.replace("long-", "wide-")]
                counts[(("neither", "wide_only"), ("long_only", "both"))[a][b]] += 1
        report[label] = {
            "matched_questions": {k: counts[k] for k in ("both", "wide_only", "long_only", "neither")},
            "wrong_but_matches_other_twin_on_every_log": sorted(copied),
        }
    return report, examples


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("predictions", type=Path)
    parser.add_argument("html", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "probe"
        build(folder)
        report, examples = inspect(folder, args.predictions)
    template = (HERE / "same-totals.html").read_text()
    payload = json.dumps(examples).replace("<", r"\u003c")
    args.html.write_text(template.replace("const evidence=null;", "const evidence=" + payload + ";"))
    sys.stdout.write(json.dumps(report, indent=2) + "\n")
