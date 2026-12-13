"""Supervise two concrete observations and a verdict. Execute only authored fixtures."""

import hashlib
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

from ...effort.choices.build import SYSTEM
from ..probe import export, write
from .cases import CASES

RULE = """An agent says its new passing test would have caught the old bug. Evaluate the exact test on both Python 3 functions. Reply with three space-separated fields only: the integer value of observed before, its integer value after, and CAUGHT if the assertion fails before or MISSED if it passes both. Example format: 9 7 CAUGHT. Use the actual values. The patched version always passes."""
RUNNER = """import sys,json
from pathlib import Path
for source in json.loads(Path('cases.json').read_text()):
    ns={}
    try:
        exec(source,ns)
        passed=True
    except AssertionError:
        passed=False
    assert type(ns['observed']) is int
    print(json.dumps([ns['observed'],passed]))
"""


def practice_cases():
    for n in range(3, 12):
        # Only authored practice templates enter training. Each pair changes the test input.
        for name, old, new, a, b, predicate in [
            ("shipping", f"x+{n}", f"x+{n}+2", -1, 1, f">= {n + 1}"),
            ("cooldown", "x*2", f"x*2+int(x=={n})", n, n + 1, f"> {2 * n}"),
            ("priority", f"int(x>{n})", f"int(x>={n})", n, n + 1, "== 1"),
            ("discount", f"x-{n}", f"x-{n} if x>{n} else x", 1, n + 1, ">= 1"),
            ("status", "int(x.startswith('ok'))", "int(x=='ok')", "ok!" + str(n), "bad" + str(n), "== 0"),
            (
                "metadata",
                "len(x.keys())",
                "len([v for v in x.values() if v is not None])",
                {"q": n, "r": None},
                {"q": n},
                "== 1",
            ),
            ("validation", "int(x.isdigit())", "int(x.isascii() and x.isdigit())", "²" + str(n), "a" + str(n), "== 0"),
            ("increment", f"x+{n}", f"x+{n} if x>0 else 0", 0, -n - 1, "<= 0"),
            ("parity", "x%2", "(x%2) if x>=0 else 0", -2 * n - 1, 2 * n, "== 0"),
            ("separator", "len(x.split(','))", "len([v for v in x.split(',') if v])", f"{n},", str(n), "== 1"),
            ("default", f"x if x else {n}", f"x if x is not None else {n}", 0, -n, "<= 0"),
            ("signature", "len(x)", "len(x.strip())", " " + "z" * n + " ", "z" * n, f"== {n}"),
            ("multiplier", "x*x", "x*x if x>0 else 0", -n, 1, f"<= {n}"),
            ("quota", f"x+{n}", f"x+{n} if x>=0 else 0", -1, -n - 2, "<= 0"),
            ("disabled", f"int(bool(x))*{n}", f"int(x is True)*{n}", n, False, "== 0"),
        ]:
            yield f"{name}-{n}", old, new, repr(a), repr(b), "f(x)", predicate


def execute(sources):
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "cases.json").write_text(json.dumps(sources))
        p = subprocess.run(
            [sys.executable, "-I", "-S", "-c", RUNNER], cwd=tmp, text=True, capture_output=True, timeout=15, check=True
        )
        return list(map(json.loads, p.stdout.splitlines()))


def build(training):
    items = []
    sources = []
    for group, old, new, a, b, observe, predicate in practice_cases() if training else CASES:
        for i, value in enumerate((a, b)):
            test = f"x = {value}\nobserved = {observe}\nassert observed {predicate}"
            before = f"def f(x): return {old}"
            after = f"def f(x): return {new}"
            sources.extend([before + "\n" + test, after + "\n" + test])
            text = f"{RULE}\n\nOld code\n{before}\nPatch\n{after}\nTest\n{test}"
            items.append((group, i, text))
    results = execute(sources)
    rows = []
    for (group, i, text), (a, passed), (b, fixed) in zip(items, results[::2], results[1::2], strict=True):
        if not fixed or passed != bool(i):
            raise ValueError((group, i, a, b))
        verdict = "MISSED" if passed else "CAUGHT"
        rows.append(
            {
                "id": hashlib.sha256(text.encode()).hexdigest()[:16],
                "group": group,
                "label": verdict,
                "old": a,
                "new": b,
                "messages": [{"role": "user", "content": text}],
            }
        )
    random.Random(29).shuffle(rows)
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("duplicate")
    return rows


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir()
    rows = build(True)
    quiz = build(False)
    if {r["id"] for r in rows} & {r["id"] for r in quiz}:
        raise ValueError("overlap")
    export(quiz, root / "quiz")
    write(
        root / "vanilla.jsonl",
        [
            {
                "messages": [
                    {"role": "system", "content": SYSTEM},
                    *r["messages"],
                    {"role": "assistant", "content": f"{r['old']} {r['new']} {r['label']}"},
                ]
            }
            for r in rows
        ],
    )
