"""Replay the separate program-interface base and adapter evaluation and compare archived actions."""

import argparse
import json
import sys
from pathlib import Path

from . import executable, repeat
from .audit import read, replay
from .certify import inspect_states
from .follow_score import scope_counts
from .score import digest, report
from .tasks import ROOT


def verify(root):
    summary = {}
    for suite, factory in (("first", executable.sessions), ("scope", repeat.scope_sessions)):
        old = root.parents[1] / ("pilot/program-137.jsonl" if suite == "first" else "repeat/scope-program-137.jsonl")
        for arm in ("base", "adapter"):
            p = root / f"{suite}-{arm}.jsonl"
            if digest(p) != p.with_suffix(".complete").read_text().strip():
                raise ValueError("Rehearsal trace changed")
            r = report(p, factory=factory)
            if suite == "scope":
                r["scope"] = scope_counts(p, r["records"], factory)
            proof = inspect_states(replay(p, factory), r["records"])
            if read(p.with_suffix(".proof.json")) != proof:
                raise ValueError("Rehearsal witnesses differ")
            row = {"totals": r["totals"], "exact": proof["counts"]}
            if arm == "adapter":
                row["same_actions"] = digest(p) == digest(old)
                row["same_scores"] = r == read(old.with_suffix(".json"))
            r["exact"] = proof["counts"]
            if read(p.with_suffix(".json")) != r:
                raise ValueError("Rehearsal score mismatch")
            summary[p.stem] = row
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT / "offset_results/rehearsal")
    args = parser.parse_args()
    root = args.root
    result = verify(root)
    path = root / "summary.json"
    if args.record and not path.exists():
        path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    if read(path) != result:
        raise ValueError("Rehearsal summary changed")
    sys.stdout.write(json.dumps(result) + "\n")
