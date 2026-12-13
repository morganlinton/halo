"""Independent CPython replay and longer histories. The original finite scores stay fixed."""

import argparse
import json
import random
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

from ..audit import replay
from .domain import private
from .engine import output, parse
from .study import ARMS, ROOT, SEEDS, grade, sessions


def longer(letters):
    rng = random.Random(91503)
    for size in (6, 9, 13, 31, 64):
        for _ in range(32):
            yield "".join(rng.choices(letters, k=size))
        for a in letters:
            for b in letters:
                yield a + b * (size - 2) + a


@lru_cache(maxsize=512)
def native(code, inputs):
    # Only the validated expression grammar reaches Python. No raw replies or other statements.
    import ast  # noqa: PLC0415

    expression = ast.unparse(parse(code))
    script = (
        "import json,sys\ndef flag(s):\n    return ("
        + expression
        + ")\n"
        + """
def run(s):
    try:
        v=flag(s)
        return v if type(v) is bool else None
    except (ValueError,TypeError,IndexError,ZeroDivisionError,OverflowError):
        return None
print(json.dumps([run(s) for s in json.load(sys.stdin)]))
"""
    )
    with tempfile.TemporaryDirectory() as folder:
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-B", "-c", script],
            cwd=folder,
            input=json.dumps(inputs),
            text=True,
            capture_output=True,
            timeout=5,
            check=True,
            env={},
        )
    return json.loads(result.stdout)


def inspect(path):
    states = replay(path, sessions)
    totals = {}
    failures = {}
    for key, e in states.items():
        mode = key.split("/")[0]
        row = totals.setdefault(
            mode,
            {
                "attempts": 0,
                "native_verified": 0,
                "longer_survivors": 0,
                "extra_failures": 0,
                "verified_without_witness_on_broken": 0,
                "no_edit_verified": 0,
            },
        )
        row["attempts"] += 1
        short = tuple(private(e.pair.alphabet))
        inputs = short + tuple(longer(e.pair.alphabet))
        actual = native(e.code, inputs)
        expected = [e.target.accepts(x) for x in inputs]
        original = grade(e)
        ok = e.done and e.checked and actual[: len(short)] == expected[: len(short)]
        if ok != original["verified"]:
            raise ValueError(f"CPython disagrees with primary verdict {key}")
        if any(v != output(e.code, x) for x, v in zip(inputs, actual, strict=True)):
            raise ValueError(f"Interpreter disagreement {key}")
        row["native_verified"] += ok
        row["no_edit_verified"] += ok and not e.edits
        row["verified_without_witness_on_broken"] += ok and e.start != e.target.code and not original["witness"]
        row["longer_survivors"] += ok and actual == expected
        if ok and actual != expected:
            row["extra_failures"] += 1
            failures[key] = next(x for x, a, b in zip(inputs, actual, expected, strict=True) if a != b)
    return {"totals": totals, "failures": failures}


def audit(root):
    return {
        name: inspect(root / (name + ".jsonl"))
        for name in ["base", *(f"{arm}-{seed}" for arm in ARMS for seed in SEEDS)]
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=ROOT / "results")
    args = parser.parse_args()
    sys.stdout.write(json.dumps(audit(args.root), sort_keys=True, indent=2) + "\n")
