"""Rebuild and score the frozen repeated-execution probe without loading a model."""

import argparse
import json
import sys
import tempfile
from pathlib import Path

from ..comparison import SEEDS
from ..rehearse import digest
from .probe import build, grade

HERE = Path(__file__).resolve().parent
RUNS = ["base", *(f"{arm}-{seed}" for seed in SEEDS for arm in ("vanilla", "paired", "shuffled"))]


def summarize(predictions):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "probe"
        build(root)
        for line in (HERE / "frozen.sha256").read_text().splitlines():
            expected, name = line.split()
            if name.startswith("probe/") and digest(root.parent / name) != expected:
                raise ValueError(f"Changed {name}")
        runs = {}
        for label in RUNS:
            result = grade(root, predictions / (label + ".jsonl"))
            runs[label] = {
                "robust": sum(result["both_wordings"].values()),
                "by_layout_and_metric": result["both_wordings"],
                "summary": result["summary"],
                "misses": [d for d in result["details"] if d["status"] != "correct"],
            }
    differences = [runs[f"paired-{s}"]["robust"] - runs[f"shuffled-{s}"]["robust"] for s in SEEDS]
    return {"paired_minus_shuffled": differences, "mean_difference": sum(differences) / len(differences), "runs": runs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(summarize(args.predictions), indent=2) + "\n")
