"""Replay complete workflow predictions using isolated SQLite workers."""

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


def load(root, path, split="dev"):
    if split not in ("dev", "test"):
        raise ValueError("Unknown evaluation split")
    if fingerprint(root, split) != json.loads((HERE / "seal.json").read_text())[split]:
        raise ValueError("Frozen workflow data changed")
    tasks = rows(root / f"{split}.jsonl")
    predictions = rows(path)
    prompts = root / "prompts.jsonl"
    hashes = HERE / ("inputs.sha256" if split == "dev" else "reserved.sha256")
    expected = dict(line.split()[::-1] for line in hashes.read_text().splitlines())
    if hashlib.sha256(prompts.read_bytes()).hexdigest() != expected["prompts.jsonl"]:
        raise ValueError("Changed evaluation prompts")
    ids = [t["id"] for t in rows(prompts)]
    if set(ids) != {t["id"] for t in tasks}:
        raise ValueError("Prompt IDs differ from tasks")
    if len(set(ids)) != len(ids) or ids != [r["id"] for r in predictions]:
        raise ValueError("Expected one prediction per prompt in frozen order")
    return tasks, {r["id"]: r["output"] for r in predictions}


def grade(root, path, split="dev"):
    tasks, predictions = load(root, path, split)
    result = score(root, tasks, predictions)
    for key in ("topic", "schema_family"):
        groups = defaultdict(lambda: defaultdict(list))
        for task, detail in zip(tasks, result["details"], strict=True):
            groups[task[key]][task["pair"]].append(detail["status"] == "correct")
        result["summary"]["pairs_by_" + key] = {k: [sum(map(all, p.values())), len(p)] for k, p in groups.items()}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    args = parser.parse_args()
    sys.stdout.write(json.dumps(grade(args.root, args.predictions, args.split), indent=2) + "\n")
