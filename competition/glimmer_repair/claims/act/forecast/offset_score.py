"""Score only after replay. Separate a correct plan from adapting it to installed behavior."""

import argparse
import json
import sys
from functools import partial
from pathlib import Path

from ..evidence.run import digest
from . import offset
from .audit import read, replay
from .certify import inspect_states
from .score import report
from .tasks import ROOT
from .witness import Unsupported, shortest

NAMES = ("base", "program-137", "direct-137", "compare-137", "predict-137")


def score(path, program):
    factory = partial(offset.sessions, program)
    r = report(path, factory=factory)
    states = replay(path, factory)
    proof = inspect_states(states, r["records"])
    r["proof"] = proof
    for mode in ("plain", "tripled"):
        keys = [k for k in states if k.startswith(mode + "/") and not k.endswith("-11")]
        exact = correct = both = 0
        for k in keys:
            e = states[k]
            ok = r["records"][k]["verified"] and k not in proof["exceptions"]
            plan = getattr(e, "expression", None)
            try:
                right = bool(plan) and shortest((plan,), e.case.ticket.expression()) is None
            except Unsupported:
                right = False
            exact += ok
            correct += right
            both += ok and right
        r["totals"][mode].update(
            repair_cases=len(keys), exact_repairs=exact, exact_plans=correct, plan_and_repair=both
        )
    return r


def main(root, record):
    for name in NAMES:
        path = root / (name + ".jsonl")
        if digest(path) != path.with_suffix(".complete").read_text().strip():
            raise ValueError("Trace changed")
        result = score(path, name in ("base", "program-137"))
        dest = path.with_suffix(".json")
        if record and not dest.exists():
            dest.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        if read(dest) != result:
            raise ValueError("Offset score mismatch")
        sys.stdout.write(name + " " + json.dumps(result["totals"]) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT / "offset_results")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    main(args.root, args.record)
