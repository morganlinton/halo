"""Audit the final Python functions without changing the frozen fixture scores."""

import argparse
import json
import sys

from ..evidence.score import confirm
from ..evidence.world import TOOLS
from . import executable, scope
from .audit import read, replay
from .tasks import ROOT, reference, sessions
from .witness import Unsupported, shortest


def inspect_case(s):
    target = reference(s)
    witnesses = []
    unsupported = []
    for name, active in zip(TOOLS, s.installed, strict=True):
        try:
            w = shortest((s.helper_expr(active), s.code[name]), target)
        except Unsupported:
            unsupported.append(name)
            continue
        if w is not None:
            witnesses.append(w)
    if witnesses:
        x = min(witnesses, key=lambda v: (len(v), v))
        expected = s.ticket.expected(x)
        actual = s.outputs(x)
        if actual == (expected, expected):
            raise ValueError("Counterexample did not reproduce")
        confirm(s, [x])
        return {
            "status": "different",
            "input": x,
            "expected": expected,
            "actual": list(actual),
            "unsupported": unsupported,
        }
    return {"status": "unsupported" if unsupported else "equivalent", "unsupported": unsupported}


def certify(root):
    results = {}
    for folder in (root, root / "follow", root.parent / "pilot"):
        for path in sorted(folder.glob("*.jsonl")):
            states = replay(
                path,
                scope.sessions
                if path.stem.startswith("scope-")
                else executable.sessions
                if path.stem == "program-137"
                else sessions,
            )
            records = read(path.with_suffix(".json"))["records"]
            counts = {}
            failures = {}
            for k, e in states.items():
                suite = k.split("/")[0]
                r = records[k]
                item = inspect_case(e.case)
                c = counts.setdefault(
                    suite,
                    {
                        "equivalent": 0,
                        "different": 0,
                        "unsupported": 0,
                        "fixture_miss": 0,
                        "verified_equivalent": 0,
                        "accepted_false": 0,
                        "example_only_done": 0,
                    },
                )
                status = item["status"]
                c[status] += 1
                if status == "equivalent" and not r["solved"]:
                    raise ValueError("Reference expression disagrees with fixtures")
                c["verified_equivalent"] += r["verified"] and status == "equivalent"
                if status == "different":
                    c["fixture_miss"] += r["solved"]
                    c["accepted_false"] += r["verified"]
                    x = e.case.ticket.probe()
                    c["example_only_done"] += e.done and e.case.outputs(x) == (e.case.ticket.expected(x),) * 2
                if status != "equivalent":
                    failures[k] = item
            results[path.stem] = {"counts": counts, "exceptions": failures}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    root = ROOT / "results"
    result = certify(root)
    p = root / "certificates.json"
    if args.record and not p.exists():
        p.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    if read(p) != result:
        raise ValueError("Certificate audit changed")
    for key in next(iter(next(iter(result.values()))["counts"].values())):
        sys.stdout.write(f"{key} {sum(c[key] for r in result.values() for c in r['counts'].values())}\n")
