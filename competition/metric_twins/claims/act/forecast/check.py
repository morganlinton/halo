"""Verify the complete private research archive with no model download."""

import sys

from . import (
    certify,
    challenge,
    copy_control,
    disagreement,
    executable,
    format_audit,
    offset_score,
    points,
    rehearsal,
    repeat,
    review,
    summary,
    verify,
)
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
    stress = ROOT / "offset_results"
    offset_score.main(stress, False)
    if rehearsal.verify(stress / "rehearsal") != read(stress / "rehearsal/summary.json"):
        raise ValueError("Reload scores changed")
    if copy_control.analyze_all(ROOT) != read(root / "copy-control.json"):
        raise ValueError("Copy control changed")
    if format_audit.audit() != read(root / "format-audit.json"):
        raise ValueError("First-action audit changed")
    if challenge.audit() != read(root / "challenge.json"):
        raise ValueError("Extra probe audit changed")
    for control, suffix in (("original", ""), ("base", "-base"), ("trained", "-trained")):
        if review.audit(control=control) != read(root / f"review{suffix}.json"):
            raise ValueError(f"Independent review changed for {control}")
    points.verify()
    hashes = [
        p.read_text().strip()
        for folder in (root, ROOT / "pilot", ROOT / "repeat")
        for p in folder.rglob("weights.sha256")
    ]
    if len(set(hashes)) != 12 or len(hashes) != 12:
        raise ValueError("Expected twelve distinct adapters")
    sys.stdout.write("All matched runs, executable repeats and diagnostic replays verified.\n")


if __name__ == "__main__":
    main()
