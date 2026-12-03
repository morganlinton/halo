"""Replay complete development predictions using isolated SQLite workers."""

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

from ..evaluate import score
from ..spending import fingerprint
from .workflows import HERE


def rows(path):
    return list(map(json.loads, path.read_text().splitlines()))


def load(root, path):
    if fingerprint(root, "dev") != json.loads((HERE / "seal.json").read_text())["dev"]:
        raise ValueError("Development data changed")
    tasks = rows(root / "dev.jsonl")
    predictions = rows(path)
    prompts = root / "prompts.jsonl"
    expected = dict(line.split()[::-1] for line in (HERE / "inputs.sha256").read_text().splitlines())
    if hashlib.sha256(prompts.read_bytes()).hexdigest() != expected["prompts.jsonl"]:
        raise ValueError("Changed development prompts")
    ids = [t["id"] for t in rows(prompts)]
    if set(ids) != {t["id"] for t in tasks}:
        raise ValueError("Prompt IDs differ from tasks")
    if len(set(ids)) != len(ids) or ids != [r["id"] for r in predictions]:
        raise ValueError("Expected one prediction per prompt in frozen order")
    return tasks, {r["id"]: r["output"] for r in predictions}


def grade(root, path):
    tasks, predictions = load(root, path)
    result = score(root, tasks, predictions)
    for key in ("topic", "schema_family"):
        groups = defaultdict(lambda: defaultdict(list))
        for task, detail in zip(tasks, result["details"], strict=True):
            groups[task[key]][task["pair"]].append(detail["status"] == "correct")
        result["summary"]["pairs_by_" + key] = {k: [sum(map(all, p.values())), len(p)] for k, p in groups.items()}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dev", type=Path)
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(grade(args.dev, args.predictions), indent=2) + "\n")
