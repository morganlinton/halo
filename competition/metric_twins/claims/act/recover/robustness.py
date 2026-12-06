"""Replay the same runtime quiz without the probe advice and the prior installation quiz unchanged."""

import argparse
import json
import sys

from . import check_python, feedback, installed_score
from .verify import ROOT, match


def verify(record):
    root = ROOT / "unprompted"
    names = ["base"] + [f"{a}-{s}" for s in feedback.SEEDS for a in ("ordinary", "recovery", "feedback")]
    for folder, arms in [(root, names), (root / "transfer", [n for n in names if n.startswith("feedback-")])]:
        if {p.stem for p in folder.glob("*.jsonl")} != set(arms):
            raise ValueError("Incomplete robustness comparison")
        for name in arms:
            path = folder / (name + ".jsonl")
            runtime = folder == root
            result = (feedback if runtime else installed_score).report(path)
            check = check_python.check(path, True, feedback.sessions if runtime else None)
            for dest, value in [(path.with_suffix(".json"), result), (folder / (name + "-python.json"), check)]:
                if record and not dest.exists():
                    dest.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
                match(dest, value)
            sys.stdout.write(f"{folder.name} {name} {result['totals']}\n")
            sys.stdout.flush()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true")
    verify(parser.parse_args().record)
