"""Score the 13 frozen predictions and compute paired comparisons on the same receipts."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

from ..evaluate import cohort, score
from .data import HERE, hashes

SEEDS = (41, 42, 43)
STYLES = ("uniform", "varied")
ARMS = ("vanilla", "paired")


def solved_pairs(tasks, details):
    pairs = defaultdict(list)
    for task, detail in zip(tasks, details, strict=True):
        assert task["id"] == detail["id"]
        pairs[task["pair"]].append(detail["status"] == "correct")
    assert len(pairs) == 24 and all(len(v) == 2 for v in pairs.values())
    return {pair for pair, answers in pairs.items() if all(answers)}


def changes(before, after):
    return {"gained": sorted(after - before), "lost": sorted(before - after), "net": len(after) - len(before)}


def summarize(corpus, directory):
    if hashes(corpus) != json.loads((HERE / "fingerprints.json").read_text()):
        raise ValueError("Corpus differs from the v2 seal")
    tasks = cohort(corpus, "test")
    names = ["base", *(f"{style}-{arm}-{seed}" for seed in SEEDS for style in STYLES for arm in ARMS)]
    totals, solved = {}, {}
    for name in names:
        rows = [json.loads(s) for s in (directory / (name + ".jsonl")).read_text().splitlines()]
        if [r["id"] for r in rows] != [t["id"] for t in tasks] or any(not isinstance(r["output"], str) for r in rows):
            raise ValueError(f"{name} has missing, duplicated or reordered quiz predictions")
        report = score(corpus, tasks, {r["id"]: r["output"] for r in rows})
        (directory / (name + "-score.json")).write_text(json.dumps(report, indent=2) + "\n")
        solved[name] = solved_pairs(tasks, report["details"])
        totals[name] = report["summary"]
    contrasts = {}
    for seed in SEEDS:
        contrasts[seed] = {}
        for fixed in STYLES:
            contrasts[seed][f"pairing_with_{fixed}_sql"] = changes(
                solved[f"{fixed}-vanilla-{seed}"], solved[f"{fixed}-paired-{seed}"]
            )
        for fixed in ARMS:
            contrasts[seed][f"variety_with_{fixed}_training"] = changes(
                solved[f"uniform-{fixed}-{seed}"], solved[f"varied-{fixed}-{seed}"]
            )
    (directory / "comparison.json").write_text(json.dumps({"scores": totals, "contrasts": contrasts}, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus", type=Path)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    summarize(args.corpus, args.directory)
