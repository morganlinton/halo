"""Score the additional control and paired scope probes from the recorded actions."""

import argparse
import json
import sys
from pathlib import Path

from ..evidence.run import digest
from . import scope
from .audit import final_evidence, replay
from .follow import ALL
from .score import report
from .tasks import ROOT, SEEDS, sessions


def scope_counts(path, records, factory=scope.sessions):
    states = replay(path, factory)
    result = {}
    for mode in ("simple", "revealing"):
        rows = {k: r for k, r in records.items() if k.startswith(mode + "/")}
        both = sum(
            all(rows[f"{mode}/{2 * i + d:02}-{ab}"]["verified"] for d in (0, 1))
            for i in range(8)
            for ab in ("00", "01", "10", "11")
        )
        misleading = accepted = example_pass = example_only = 0
        for k, r in rows.items():
            e = states[k]
            s = e.case
            x = s.ticket.probe()
            matches = s.outputs(x) == (s.ticket.expected(x),) * 2
            example_pass += matches
            example_only += matches and r["false_done"]
            accept = final_evidence(e) == "match"
            accepted += accept
            misleading += accept and r["false_done"]
        result[mode] = {
            "both": both,
            "self_agreement": accepted,
            "false_self_agreement": misleading,
            "public_correct": example_pass,
            "public_correct_false_done": example_only,
        }
    return result


def main(root, record):
    names = (
        [f"direct-{seed}" for seed in SEEDS]
        + ["scope-base"]
        + [f"scope-{arm}-{seed}" for arm in ALL for seed in SEEDS]
    )
    for name in names:
        p = root / (name + ".jsonl")
        if digest(p) != p.with_suffix(".complete").read_text().strip():
            raise ValueError("Trace digest mismatch")
        paired = name.startswith("scope-")
        r = report(p, factory=scope.sessions if paired else sessions)
        if paired:
            r["scope"] = scope_counts(p, r["records"])
        dest = p.with_suffix(".json")
        if record and not dest.exists():
            dest.write_text(json.dumps(r, indent=2, sort_keys=True) + "\n")
        if json.loads(dest.read_text()) != r:
            raise ValueError("Score mismatch")
        sys.stdout.write(name + " " + json.dumps(r["totals"]) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT / "results" / "follow")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    main(args.root, args.record)
