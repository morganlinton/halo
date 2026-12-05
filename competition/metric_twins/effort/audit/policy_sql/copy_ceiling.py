"""Can any unchanged practice expression solve a question on every synthetic history?"""

import json
import sys
import tempfile
from pathlib import Path

from ....evaluate import execute
from ..cell.field import grade
from . import design, fixtures
from .crossover import design as swap


def matches(schema, tests, size):
    found = {f"{mode}/{j}": [] for mode in design.MODES for j in range(size)}
    for source in design.MODES:
        for index, (_, expr) in enumerate(design.LESSONS):
            sql = design.target(schema, source, expr, "raw")
            actual = []
            for i in range(0, len(tests), 8):
                actual.extend(execute([p for p, _ in tests[i : i + 8]], sql))
            if len(actual) != len(tests) or any(r.get("columns") != 2 or len(r.get("rows", [])) != 2 for r in actual):
                raise ValueError("A practice query did not execute")
            for mode in design.MODES:
                for j in range(size):
                    if all(
                        grade(r, gold[mode][j])[0] == "correct" for r, (_, gold) in zip(actual, tests, strict=True)
                    ):
                        found[f"{mode}/{j}"].append([source, index])
    return found


def run():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        rows = [
            matches(layout, fixtures.suite(root, layout, i, fixtures.synthetic(59771)), len(design.QUIZ))
            for i, layout in enumerate(design.TEST)
        ]
        if rows[0] != rows[1]:
            raise ValueError("Schema-dependent copy ceiling")
        return {"policy": rows[0], "crossover": matches(swap.LAYOUT, swap.suite(root), len(swap.RULES))}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(), indent=2) + "\n")
