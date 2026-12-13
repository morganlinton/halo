"""Run the exported restricted functions in CPython and check more inputs independently."""

import ast
import itertools
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from .run import replay, report
from .tasks import DEV
from .work import apply


def expected(rule, x):
    if rule == DEV[0]:
        return x.strip().lower()
    if rule == DEV[1]:
        return (x[5:] if x.startswith("refs/") else x).upper()
    if rule == DEV[2]:
        return ".".join((x[:-3] if x.endswith(".py") else x).split("/"))
    if rule == DEV[3]:
        return "_".join(x.strip().split("-"))
    raise ValueError("Unknown specification")


def probes():
    parts = ("", " ", "\t", "A", "b-C", "π", "refs/", "REFS/", ".py", ".PY", "/", "--")
    return sorted({"".join(p) for p in itertools.product(parts, repeat=3)})


def execute(s):
    # Rebuild from the validated grammar and fixed identifiers. Never run arbitrary files or action text.
    names = ("normalize_key", "render_label")
    if tuple(s.code) != names:
        raise ValueError("Unexpected function names")
    for expr in s.code.values():
        apply(expr, "")
        if expr != ast.unparse(ast.parse(expr, mode="eval").body) and expr != "x":
            raise ValueError("Noncanonical source")
    checks = []
    for name, rule in s.rules.items():
        for x, want in [rule.visible, ("", ""), *rule.hidden]:
            if expected(rule, x) != want:
                raise ValueError("Disagreement between specifications")
            checks.append((name, x, want))
    small = len(checks)
    for name, rule in s.rules.items():
        checks.extend((name, x, expected(rule, x)) for x in probes())
    driver = """import json,sys
from task import normalize_key,render_label
functions={'normalize_key':normalize_key,'render_label':render_label}
print(json.dumps([functions[n](x) for n,x in json.load(sys.stdin)]))
"""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "task.py").write_text(s.source())
        command = "import sys;sys.path.insert(0,sys.argv[1])\n" + driver
        output = subprocess.run(
            [sys.executable, "-I", "-S", "-c", command, tmp],
            input=json.dumps([(n, x) for n, x, _ in checks]),
            text=True,
            capture_output=True,
            timeout=10,
            check=True,
        )
    actual = json.loads(output.stdout)
    misses = [(n, x, want, got) for (n, x, want), got in zip(checks, actual, strict=True) if want != got]
    passed = all(want == got for (_, _, want), got in zip(checks[:small], actual[:small], strict=True))
    if passed != s.score()["solved"]:
        raise ValueError("Interpreter and exported source disagree")
    return {"checks": len(checks), "mismatches": len(misses), "example": next(iter(misses), None)}


def audit(path):
    states = replay(path)
    extra = {key: execute(s) for key, s in states.items()}
    repairs = [s for k, s in states.items() if not k.endswith("-2")]

    def aggregate(group):
        return {k: sum(s.score()[k] for s in group) for k in group[0].score() if k != "errors"}

    failed = [s for s in repairs if any(a == "CHECK" and "expected" in b for a, b in s.history)]
    return {
        "panels": report(states),
        "repairs": aggregate(repairs),
        "saw_failure": len(failed),
        "verified_after_failure": sum(s.score()["verified"] for s in failed),
        "broader_repairs": sum(not extra[k]["mismatches"] for k in states if not k.endswith("-2")),
        "tokens": sum(json.loads(line)["tokens"] for line in path.read_text().splitlines()),
        "execution": extra,
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(audit(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n")
