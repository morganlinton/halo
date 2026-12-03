"""Build a standalone consistency comparison from replayed scores."""

import argparse
import json
from pathlib import Path

from .key_mix import HERE, cohorts
from .report import ARMS


def build(dev, report, output):
    groups = cohorts(dev)
    questions = {}
    for variant, tasks in groups.items():
        for task in tasks:
            if task["id"].startswith("cents/"):
                continue
            key = task["pair"]
            item = questions.setdefault(key, {"original": [], "alternate": []})
            if variant == "glossary":
                continue
            item["alternate" if variant == "wording" else "original"].append(task["question"])
    runs = report["runs"]
    names = ["base", *(prefix + a for a in ARMS[1:] for prefix in ("old-", ""))]
    data = {"questions": questions, "names": names, "runs": runs}
    template = (HERE / "key_demo.html").read_text()
    output.write_text(template.replace("/*DATA*/", json.dumps(data).replace("<", r"\u003c")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dev", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.dev, json.loads(args.report.read_text()), args.output)
