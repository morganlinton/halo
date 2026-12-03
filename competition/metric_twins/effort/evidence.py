"""Verify recorded held-out evidence and summarize consistency across training seeds."""

import argparse
import json
import sys
import tempfile
from pathlib import Path

from .comparison import PRIMARY, RUNS, SEEDS, compare
from .grade import rows
from .rehearse import digest
from .reserved import prepare, settings
from .workflows import HERE


def consistency(pairs, runs, arm):
    solved = []
    for seed in SEEDS:
        run = runs[f"{arm}-{seed}"]
        missed = {pairs[d["id"]] for d in run["misses"]}
        correct = set(pairs.values()) - missed
        if len(correct) != run["answerable_pair_accuracy"]["correct"]:
            raise ValueError("Pair counts disagree")
        solved.append(correct)
    return {
        "total_across_seeds": sum(map(len, solved)),
        "solved_every_seed": sorted(set.intersection(*solved)),
        "missed_every_seed": sorted(set(pairs.values()) - set.union(*solved)),
    }


def verify(source):
    expected = {}
    for label in RUNS:
        arm, _ = settings(label)
        if arm != "base":
            expected[arm] = (HERE / "results/training" / arm / "adapter.sha256").read_text().split()[0]
    if json.loads((source / "weights.json").read_text()) != expected:
        raise ValueError("Recorded adapter hashes differ from training")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "quiz"
        prepare(root)
        report = compare(root, source, "test")
        if report != json.loads((source / "report.json").read_text()):
            raise ValueError("CPU replay differs from the recorded comparison")
        pairs = {t["id"]: t["pair"] for t in rows(root / "test.jsonl")}
    result = {arm: consistency(pairs, report["runs"], arm) for arm in ("vanilla", "paired")}
    result["identical_repeat_files"] = {
        label: digest(source / f"{label}.jsonl") == digest(source / f"{settings(label)[0]}.jsonl")
        for label in RUNS
        if "-repeat-" in label
    }
    result["selected"] = PRIMARY
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(verify(args.source), indent=2) + "\n")
