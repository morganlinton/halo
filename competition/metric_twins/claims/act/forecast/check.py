"""Verify the complete private research archive with no model download."""

import sys

from . import certify, disagreement, executable, repeat, summary, verify
from .audit import read
from .tasks import ROOT, SEEDS


def main():
    root = ROOT / "results"
    verify.verify(root, False)
    executable.score(ROOT / "pilot", False)
    repeat.score(ROOT / "repeat", False)
    if read(ROOT / "pilot/training.json") != read(ROOT / "repeat/training.json"):
        raise ValueError("Program practice changed across jobs")
    if certify.certify(root) != read(root / "certificates.json"):
        raise ValueError("Counterexample audit changed")
    reviews = {
        f"{suite}-{seed}": disagreement.review(root, seed, suite == "scope")
        for suite in ("first", "scope")
        for seed in SEEDS
    }
    if reviews != read(root / "disagreements.json"):
        raise ValueError("Disagreement audit changed")
    if summary.results(root) != read(root / "summary.json"):
        raise ValueError("Per-checkpoint totals changed")
    hashes = [p.read_text().strip() for p in ROOT.rglob("weights.sha256")]
    if len(set(hashes)) != 12 or len(hashes) != 12:
        raise ValueError("Expected twelve distinct adapters")
    sys.stdout.write("All matched runs, executable repeats and diagnostic replays verified.\n")


if __name__ == "__main__":
    main()
