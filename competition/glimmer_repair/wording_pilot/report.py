"""Score all frozen predictions and count correct answers for each spending scope."""

import argparse
import json
from collections import Counter
from pathlib import Path

from ..evaluate import cohort
from ..spending import fingerprint
from ..spending_v2.report import score_grid
from .pilot import CONDITIONS

HERE = Path(__file__).resolve().parent


def summarize(corpus, directory):
    expected = json.loads((HERE / "seal.json").read_text())["test"]
    if fingerprint(corpus, "test") != expected:
        raise ValueError("Quiz differs from the frozen wording experiment")
    score_grid(corpus, directory, CONDITIONS, "wording", "new_wording")
    tasks = cohort(corpus, "test")
    path = directory / "comparison.json"
    report = json.loads(path.read_text())
    for name, summary in report["scores"].items():
        details = json.loads((directory / (name + "-score.json")).read_text())["details"]
        scopes = {}
        for task, result in zip(tasks, details, strict=True):
            scope = task["contract"]["metric"]
            scopes.setdefault(scope, Counter())[result["status"]] += 1
        summary["by_scope"] = scopes
    path.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus", type=Path)
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    summarize(args.corpus, args.predictions)
