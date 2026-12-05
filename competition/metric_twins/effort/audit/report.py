"""Rebuild both quizzes and rescore archived predictions without a GPU."""

import argparse
import hashlib
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

from ...evaluate import score
from ..grade import grade, rows
from ..reserved import prepare
from .quiz import build

HERE = Path(__file__).resolve().parent
HELD = HERE.parent / "held_out"


def checked(root):
    tasks = build(root)
    for line in (HERE / "frozen.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Quiz changed: {name}")
    return tasks


def answers(tasks, path):
    data = rows(path)
    if [r["id"] for r in data] != [t["id"] for t in tasks] or any(not isinstance(r["output"], str) for r in data):
        raise ValueError(f"Incomplete or reordered predictions in {path}")
    return {r["id"]: r["output"] for r in data}


def summarize(tasks, report):
    pairs = {}
    for task, detail in zip(tasks, report["details"], strict=True):
        pairs.setdefault(task["pair"], []).append(detail["status"] == "correct")
    summary = report["summary"]
    solved = [name for name, flags in pairs.items() if all(flags)]
    return {
        "pairs": len(solved),
        "singles": summary["answerable_single_accuracy"]["correct"],
        "runnable": summary["valid_sql_per_answerable"]["correct"],
        "wrong": summary["failures"].get("wrong_result", 0),
        "failures": summary["failures"],
        "solved": solved,
    }


def stability(group):
    out = {}
    for method in ("vanilla", "paired"):
        sets = [set(group[f"{method}-{seed}"]["solved"]) for seed in (41, 42, 43)]
        out[method] = {
            "all": sorted(set.intersection(*sets)),
            "variable": sorted(set.union(*sets) - set.intersection(*sets)),
        }
    return out


def compare(folder):
    weights = json.loads((HELD / "weights.json").read_text())
    if json.loads((folder / "weights.json").read_text()) != weights:
        raise ValueError("Adapter inventory changed")
    result = {}
    with tempfile.TemporaryDirectory() as tmp:
        new, old = Path(tmp) / "new", Path(tmp) / "old"
        tasks = checked(new)
        for mode in ("plain", "worked"):
            group = result[mode] = {}
            for name in ["base", *weights]:
                predictions = answers(tasks, folder / f"{mode}-{name}.jsonl")
                group[name] = summarize(tasks, score(new, tasks, predictions))
            result[mode + "_stability"] = stability(group)
        prepare(old)
        tasks = rows(old / "test.jsonl")
        paths = {name: HELD / (name + ".jsonl") for name in ["base", *weights]}
        paths.update(
            {
                p.stem: p
                for p in [folder / f"original-worked-{name}.jsonl" for name in ("base", "vanilla-41", "paired-41")]
            }
        )
        for arm in ("base", "fresh"):
            paths["repeat-" + arm] = folder / f"repeat-{arm}-answers.jsonl"
        group = result["original"] = {name: summarize(tasks, grade(old, p, "test")) for name, p in paths.items()}
        result["original_stability"] = stability(group)
        result["base_identical"] = paths["base"].read_bytes() == paths["repeat-base"].read_bytes()
        result["fresh_changes"] = dict(
            Counter(
                (a == b)
                for a, b in zip(
                    answers(tasks, paths["vanilla-41"]).values(),
                    answers(tasks, paths["repeat-fresh"]).values(),
                    strict=True,
                )
            )
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    sys.stdout.write(json.dumps(compare(parser.parse_args().folder), indent=2) + "\n")
