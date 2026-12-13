"""Test two retry dashboard queries on small synthetic histories without opening production data."""

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

from ....evaluate import execute
from ..cell.field import grade
from . import fixtures
from .design import TEST, Schema

# Each agent receives a list of tasks. Each task lists (success, tokens) for its attempts.
CASES = {
    "no-rescue": [[[(0, 12000), (0, 12000)]], [[(1, 12000), (1, 12000)]]],
    "different-bills": [[[(1, 60000), (0, 400000)]], [[(0, 60000), (1, 400000)]]],
    "unequal-retries": [[[(0, 50000), (1, 50000)], [(0, 100000)] * 4], [[(1, 50000)] * 4, [(1, 50000), (0, 100000)]]],
    "break-even": [[[(1, 250000), (0, 80000)]], [[(0, 80000), (1, 250001)]]],
}


def verify(layout, gain, cost, save=None):
    with tempfile.TemporaryDirectory() as tmp:
        tests = []
        for name, groups in CASES.items():
            path = Path(tmp) / (name + ".sqlite")
            tests.append((path, fixtures.make(path, layout, groups, True)))
        paths = [p for p, _ in tests]
        answers = [execute(paths, sql) for sql in (gain, cost)]
        failures = []
        for i, (path, gold) in enumerate(tests):
            for label, j, rows in zip(("rescue", "extra_tokens"), (6, 4), answers, strict=True):
                result = rows[i]
                outcome, _ = grade(result, gold[j])
                if outcome != "correct":
                    if not failures and save is not None:
                        with save.open("xb") as out:
                            out.write(path.read_bytes())
                    failures.append(
                        {
                            "fixture": path.stem,
                            "metric": label,
                            "reason": outcome,
                            "expected_AB": gold[j],
                            "returned": result,
                        }
                    )
        return {"checks": len(tests) * 2, "passed": not failures, "failures": failures}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rescue", type=Path)
    parser.add_argument("extra_tokens", type=Path)
    parser.add_argument("--save", type=Path, help="Save the first failing synthetic database at a new path")
    parser.add_argument("--names", nargs=6, metavar=("TABLE", "AGENT", "TASK", "RUN", "SUCCESS", "TOKENS"))
    args = parser.parse_args()
    layout = TEST[2]
    if args.names:
        if (
            any(not re.fullmatch("[A-Za-z_][A-Za-z_0-9]*", n) for n in args.names)
            or len({n.lower() for n in args.names[1:]}) != 5
        ):
            parser.error("Use simple identifiers and distinct column names")
        layout = Schema(*args.names)
    result = verify(layout, args.rescue.read_text(), args.extra_tokens.read_text(), args.save)
    sys.stdout.write(json.dumps(result, indent=2) + "\n")
    return int(not result["passed"])


if __name__ == "__main__":
    sys.exit(main())
