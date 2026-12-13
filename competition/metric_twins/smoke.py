"""Build the January hoodie example and check an oracle and a deliberately swapped answer."""

import argparse
import json
import random
import sys
from datetime import date
from pathlib import Path

from .evaluate import reference, score
from .generate import dump_rows, make_case
from .questions import CLARIFICATIONS


def smoke(directory):
    directory.mkdir(parents=True, exist_ok=False)
    tasks = make_case(directory, "train", 0, random.Random(2), date(2026, 1, 1))
    dump_rows(directory / "questions.jsonl", tasks)
    outputs = {t["id"]: t["sql"] or CLARIFICATIONS[t["slot"]] for t in tasks}
    oracle = score(directory, tasks, outputs)["summary"]
    if oracle["answerable_pair_accuracy"]["correct"] != 3 or oracle["clarification_accuracy"]["correct"] != 2:
        raise ValueError(oracle)
    sys.stdout.write("Oracle: 3/3 pairs, 6/6 answerable questions, 2/2 clarifications" + "\n")
    for name in tasks[0]["fixtures"]:
        path = directory / name
        values = [reference(path, task["sql"])["rows"][0][0] for task in tasks[:2]]
        sys.stdout.write(f"{path.stem}: by order date = {values[0]}, by return date = {values[1]}" + "\n")
    outputs[tasks[1]["id"]] = tasks[0]["sql"]
    report = score(directory, tasks, outputs)
    result = report["details"][1]
    if result["failed_fixtures"] != ["boundary"]:
        raise ValueError(result)
    sys.stdout.write("Swapped date query: 2/3 pairs, 5/6 answerable questions; failed fixture = boundary" + "\n")
    (directory / "swapped-report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("new_directory", type=Path)
    smoke(p.parse_args().new_directory)
