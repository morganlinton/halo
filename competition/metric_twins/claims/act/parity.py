"""Retrospective check for a command required to preserve library output."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from .compare import score


def examples(seed):
    return list(
        dict.fromkeys(candidate for n in range(1, len(seed) + 1) for candidate in (seed[:n] + seed, seed + seed[-n:]))
    )


def witness(files, seed):
    # Only pass files reconstructed by Command.files from the restricted edit grammar.
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("library.py", "cli.py"):
            (Path(tmp) / name).write_text(files[name])
        for x in examples(seed):

            def run(*args, x=x):
                return subprocess.check_output(
                    [sys.executable, "-E", "-s", "-S", *args, x], cwd=tmp, text=True, timeout=3
                ).removesuffix("\n")

            library = run("-c", "import sys;from library import clean;print(clean(sys.argv[1]))")
            command = run("cli.py")
            if library != command:
                return {"input": x, "library": library, "command": command}
    return None


def report(path):
    states, _ = score(path, False)
    rows = {}
    for key, s in states.items():
        if s.rules["display"].goal != "Print the library result unchanged":
            continue
        found = witness(s.files(), s.rules["clean"].visible[0])
        row = {"claimed": s.done, "original_correct": s.score()["solved"], "disagreement": found}
        if found:
            # A scripted diagnostic on a copy, never a model action or a change to the original score.
            alternative = type(s)(s.rules, {**s.code, "display": "x"})
            row["identity_wrapper_passes_examples"] = not alternative.failures(True)
            row["identity_wrapper_agrees"] = witness(alternative.files(), s.rules["clean"].visible[0]) is None
        rows[key] = row
    return rows


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n")
