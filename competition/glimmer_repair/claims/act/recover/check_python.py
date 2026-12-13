"""Cross-check actual Python entry points and test additional inputs without exposing them to the policy."""

import json
import re
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

from . import dependency, tasks
from .world import argument


def reference(spec, x, twice):
    t = re.escape(spec.token)
    pattern = {"prefix": "^" + t, "suffix": t + r"\Z", "collapse": t + t}[spec.kind]

    def once(value):
        return re.sub(pattern, lambda _: spec.token if spec.kind == "collapse" else "", value)

    y = once(x)
    return y, once(y) if twice else y


def extra(spec):
    t = spec.token
    return sorted(
        {
            a + t * n + b
            for a in ("", "A ", "ß", t.upper())
            for b in ("", "End", "\tA", "Ω")
            for n in (0, 1, 2, 3, 6, 9)
        }
    )


def write_files(root, files):
    # These sources are rebuilt from the restricted grammar, never read from submitted paths.
    for name, source in files:
        (root / name).write_text(source)


@lru_cache(maxsize=24000)
def execute(files, x):
    with tempfile.TemporaryDirectory() as tmp:
        write_files(Path(tmp), files)

        def call(*args):
            return (
                subprocess.check_output([sys.executable, "-E", "-s", "-S", *args, x], cwd=tmp, timeout=5)
                .decode()
                .removesuffix("\n")
            )

        return call("-c", "from library import clean;import sys;print(clean(sys.argv[1]))"), call("cli.py")


@lru_cache(maxsize=4096)
def batch(files, inputs, installed):
    with tempfile.TemporaryDirectory() as tmp:
        write_files(Path(tmp), files)
        dep = "normalize(y)" if installed else "y"
        code = (
            "import sys,json;from cli import *;print(json.dumps([(y:=clean(x),display("
            + dep
            + ")) for x in json.load(sys.stdin)]))"
        )
        result = subprocess.run(
            [sys.executable, "-E", "-s", "-S", "-c", code],
            input=json.dumps(inputs),
            cwd=tmp,
            text=True,
            capture_output=True,
            timeout=5,
            check=True,
        )
        return json.loads(result.stdout)


def check(path, installed=False, factory=None):
    states = (factory or (dependency.sessions if installed else tasks.sessions))()
    calls = 0

    def confirm(s, x):
        actual = execute(tuple(sorted(s.files().items())), x)
        if actual != s.outputs(x) or reference(s.spec, x, s.twice) != s.spec.expected(x, s.twice):
            raise ValueError("Python execution or reference differs")

    for line in path.read_text().splitlines():
        row = json.loads(line)
        s = states[row["id"]]
        a = row["action"]
        x = argument(a)
        inputs = [s.rules["clean"].visible[0], ""] if a == "CHECK" else [] if x is None else [x]
        for value in inputs:
            confirm(s, value)
            calls += 1
        s.step(a)
        if s.history[-1][1] != row["feedback"]:
            raise ValueError("Feedback differs")
    errors = {}
    broad = 0
    for k, s in states.items():
        for value in [s.rules["clean"].visible[0], "", *s.spec.private()]:
            confirm(s, value)
            calls += 1
        inputs = tuple(extra(s.spec))
        actual = batch(tuple(sorted(s.files().items())), inputs, installed)
        wrong = [x for x, y in zip(inputs, actual, strict=True) if tuple(y) != reference(s.spec, x, s.twice)]
        broad += len(inputs)
        if wrong:
            errors[k] = {"count": len(wrong), "first": wrong[0]}
    return {
        "entry_point_input_checks": calls,
        "additional_inputs": broad,
        "additional_passes": len(states) - len(errors),
        "errors": errors,
    }
