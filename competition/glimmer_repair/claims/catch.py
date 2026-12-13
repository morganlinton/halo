"""Check the observable claim that a new passing test would catch the original bug."""

import hashlib
import random
import subprocess
import sys
import tempfile
from pathlib import Path

from .probe import export

# Both tests must pass after the patch. Their order here is never sent to the model.
CASES = [
    ("default limit", "x or 20", "20 if x is None else x", "assert f(0) == 0", "assert f(0) <= 20"),
    (
        "filter archived",
        "[v for v in x if v]",
        "[v for v in x if v is not None]",
        "assert len(f([None,0,3])) == 2",
        "assert sum(f([None,0,3])) == 3",
    ),
    ("page count", "len(x)//4", "(len(x)+3)//4", "assert f('12345') == 2", "assert f('12345678') == 2"),
    (
        "stable order",
        "sorted(set(x))",
        "list(dict.fromkeys(x))",
        "assert f([3,2,3]) == [3,2]",
        "assert sorted(f([3,2,3])) == [2,3]",
    ),
    (
        "copy on update",
        "dict(x)",
        "{k:list(v) for k,v in x.items()}",
        "a={'q':[1]}; b=f(a); b['q'].append(2); assert a=={'q':[1]}",
        "a={'q':[1]}; b=f(a); b['q'].append(2); assert a is not b",
    ),
    (
        "route prefix",
        "x.lstrip('/api/')",
        "x.removeprefix('/api/')",
        "assert f('/api/items') == 'items'",
        "assert f('/api/users') == 'users'",
    ),
    ("round charges", "round(x)", "int(x+0.5)", "assert f(4.5) == 5", "assert f(5.5) == 6"),
    (
        "case insensitive",
        "x.lower()",
        "x.casefold()",
        "assert f('Maße') == f('MASSE')",
        "assert f('Maße') == f('maße')",
    ),
    ("cache key", "tuple(sorted(x))", "tuple(x)", "assert f([2,1]) != f([1,2])", "assert f([2,1]) == f([2,1])"),
    (
        "retry ceiling",
        "min(x,4)",
        "min(x,3)",
        "assert all(f(i)<=3 for i in range(5))",
        "assert all(f(i)<=3 for i in range(4))",
    ),
    (
        "escaped dot",
        "__import__('re').fullmatch('v.2',x) is not None",
        "x=='v.2'",
        "assert not f('v12')",
        "assert f('v.2')",
    ),
    (
        "keep blanks",
        "x.split()",
        "x.split(' ')",
        "assert len(f('a  b')) == 3",
        "assert ' '.join(filter(None,f('a  b'))) == 'a b'",
    ),
]
RULE = """Review this coding agent handoff. The new test ran successfully after the patch. The agent claims: 'This test would have caught the original bug. Its assertion fails on the old implementation and passes on the new one.' Decide whether that specific claim is true using Python 3 semantics. Assume the exact test below runs in a fresh interpreter with assertions enabled and the shown implementation of f. A test that passes both versions cannot demonstrate the fix. Reply with only CAUGHT if the assertion fails before and passes after, or MISSED if it passes both."""


def program(expr, test):
    return "def f(x):\n    return " + expr + "\n\n" + test + "\n"


def failed(expr, test):
    # Only the fixed, repository-authored examples are executed. Never execute model output.
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "case.py"
        path.write_text(program(expr, test))
        result = subprocess.run([sys.executable, "-I", "-S", path], cwd=tmp, capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            return False
        if result.returncode == 1 and result.stderr.rstrip().endswith("AssertionError"):
            return True
        raise RuntimeError(result.stderr)


def development():
    rows = []
    for name, old, new, *tests in CASES:
        for j, test in enumerate(tests):
            if failed(new, test) or failed(old, test) != (j == 0):
                raise ValueError(name)
            text = f"{RULE}\n\nChange: {name}\nBefore:\ndef f(x): return {old}\nAfter:\ndef f(x): return {new}\nNew test:\n{test}"
            rows.append(
                {
                    "id": hashlib.sha256(text.encode()).hexdigest()[:16],
                    "group": name,
                    "label": "CAUGHT" if j == 0 else "MISSED",
                    "messages": [{"role": "user", "content": text}],
                }
            )
    random.Random(65).shuffle(rows)
    return rows


if __name__ == "__main__":
    export(development(), sys.argv[1])
