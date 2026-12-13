"""Use two proposed repairs to choose one extra public test, without reading the answer key."""

import argparse
import json
import sys
from pathlib import Path

from ..evidence.world import TOOLS
from . import scope
from .audit import read, replay
from .tasks import ROOT, SEEDS, sessions
from .witness import Unsupported, shortest


def propose(first, second):
    candidates = []
    for tool in TOOLS:
        try:
            x = shortest((first[tool],), second[tool])
        except Unsupported:
            continue
        if x is not None:
            candidates.append(x)
    return min(candidates, key=lambda x: (len(x), x), default=None)


def compare(public, first, second, run_first, run_second):
    # Only the public example, two proposed wrappers and black-box execution are available.
    a, b = run_first(public), run_second(public)
    if a != b:
        return {"flag": "public", "input": public, "first": list(a), "second": list(b)}
    x = propose(first, second)
    if x is None or x == public:
        return {"flag": "none", "extra": False}
    a, b = run_first(x), run_second(x)
    if a == b:
        return {"flag": "none", "extra": True}
    return {"flag": "extra", "input": x, "first": list(a), "second": list(b)}


def review(root, seed, paired):
    prefix = "scope-" if paired else ""
    first = (root / "follow" if paired else root) / (prefix + f"compare-{seed}.jsonl")
    second = root / "follow" / (prefix + f"direct-{seed}.jsonl")
    factory = scope.sessions if paired else sessions
    left, right = [replay(p, factory) for p in (first, second)]
    decisions = {}
    for k, e in left.items():
        if k.startswith("blind/") or not e.done or not e.case.checked:
            continue
        a, b = e.case, right[k].case
        decisions[k] = compare(a.ticket.probe(), a.code, b.code, a.outputs, b.outputs)
    # Join correctness only after the review decisions are fixed.
    scores = read(first.with_suffix(".json"))["records"]
    counts = {}
    for k, r in decisions.items():
        c = counts.setdefault(
            k.split("/")[0],
            {
                "eligible": 0,
                "false": 0,
                "extra_tests": 0,
                "public_flags": 0,
                "public_false": 0,
                "extra_flags": 0,
                "extra_false": 0,
            },
        )
        wrong = scores[k]["false_done"]
        c["eligible"] += 1
        c["false"] += wrong
        c["extra_tests"] += r["flag"] == "extra" or r.get("extra", False)
        if r["flag"] != "none":
            c[r["flag"] + "_flags"] += 1
            c[r["flag"] + "_false"] += wrong
    return {"counts": counts, "decisions": decisions}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    root = args.root
    result = {
        f"{suite}-{seed}": review(root, seed, suite == "scope") for suite in ("first", "scope") for seed in SEEDS
    }
    path = root / "disagreements.json"
    if args.record and not path.exists():
        path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    if read(path) != result:
        raise ValueError("Review decisions changed")
    for name, row in result.items():
        sys.stdout.write(name + " " + json.dumps(row["counts"]) + "\n")
