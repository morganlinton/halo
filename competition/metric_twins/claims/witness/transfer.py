"""A fresh panel of explicit assertions. No retraining or selection on these cases."""

import hashlib
import random
import sys

from ..probe import export
from .data import execute

# Each row gives the old expression, replacement and two input / predicate pairs.
CASES = [
    ("billing blocks", "x//8", "(x+7)//8", 17, "== 3", 19, "> 1"),
    ("leap year", "int(x%4==0)", "int(x%400==0 or (x%4==0 and x%100!=0))", 1900, "== 0", 2000, "== 1"),
    ("leading zeros", "len(str(int(x)))", "len(x)", "0042", "== 4", "0008", "> 0"),
    ("last delimiter", "len(x.split(':')[1])", "len(x.rsplit(':',1)[1])", "h:ab:c", "== 1", "r:ab:yz", "== 2"),
    ("window width", "sum(x[:3])", "sum(x[-3:])", [1, 0, 0, 4], "== 4", [3, 1, 2, 3], "== 6"),
    ("negative rounding", "int(x/3)", "x//3", -4, "== -2", -6, "== -2"),
    ("nonempty rows", "len(x)", "sum(bool(s.strip()) for s in x)", [" ", "a"], "== 1", ["a", " "], "> 0"),
    ("exclusive stop", "sum(range(x+1))", "sum(range(x))", 4, "== 6", 3, "> 1"),
    (
        "first duplicate",
        "len(x)-len(set(x))",
        "sum(x.count(v)>1 for v in set(x))",
        [1, 1, 1],
        "== 1",
        [1, 1, 2, 2],
        "== 2",
    ),
    ("hex input", "int(x)", "int(x,16)", "11", "== 17", "15", "> 12"),
    ("case sensitive token", "x.lower().count('id')", "x.count('id')", "ID id", "== 1", "id ID", "> 0"),
    ("nested records", "len(x)", "sum(len(v) for v in x)", [[1, 2], [3]], "== 3", [[4], []], "< 4"),
    ("elapsed midnight", "x[1]-x[0]", "(x[1]-x[0])%24", [22, 2], "== 4", [1, 5], "== 4"),
    ("truncate cents", "sum(int(v) for v in x)", "int(sum(x))", [1.5, 1.5], "== 3", [2.5, 2.5], "> 2"),
    ("slash count", "x.count('/')", "len([p for p in x.split('/') if p])", "a/b", "== 2", "/a/b", "== 2"),
    ("reverse lookup", "x.index(7)", "len(x)-1-x[::-1].index(7)", [7, 1, 7], "== 2", [0, 7, 2], "== 1"),
    ("flags", "int(x==2)", "int(bool(x & 2))", 6, "== 1", 2, "== 1"),
    ("floor at zero", "x-5", "max(0,x-5)", 3, "== 0", 2, "< 1"),
    ("run length", "len(set(x))", "sum(i==0 or v!=x[i-1] for i,v in enumerate(x))", "aba", "== 3", "abba", "> 1"),
    ("multiple anchors", "x.count('#')", "int('#' in x)", "a##", "== 1", "##b", "> 0"),
    ("column alignment", "x+4-x%4", "x+(-x)%4", 8, "== 8", 7, "== 8"),
    ("weighted votes", "sum(x)", "sum((i+1)*v for i,v in enumerate(x))", [2, 1], "== 4", [1, 2], "> 2"),
    ("trailing separators", "len(x.strip('.'))", "len(x.rstrip('.'))", ".a.", "== 2", "a..", "== 1"),
    ("round trip", "len(x.encode('utf-16-le'))", "len(x)", "abc", "== 3", "xy", "> 1"),
]

RULE = """Review a proposed patch and one passing check. The author says this check would have failed before the change. Simulate both Python 3 runs independently. Give only the old value of actual, the new value of actual, and CAUGHT if the old assertion fails or MISSED if it passes. Use three space-separated fields. The two values are integers. The new assertion always passes."""


def quiz():
    items = []
    programs = []
    for name, old, new, a, pa, b, pb in CASES:
        for value, predicate in [(a, pa), (b, pb)]:
            check = f"actual = compute({value!r})\nassert actual {predicate}"
            text = f"{RULE}\n\nChange under review\n def compute(x):\n-    return {old}\n+    return {new}\n\nAdded check\n{check}"
            items.append((name, text))
            programs.extend(
                f"def compute(x): return {expr}\n" + check.replace("actual =", "actual = observed =", 1)
                for expr in [old, new]
            )
    outcomes = execute(programs)
    rows = []
    for i, ((name, text), (old, passed), (new, fixed)) in enumerate(
        zip(items, outcomes[::2], outcomes[1::2], strict=True)
    ):
        if not fixed or passed != bool(i % 2):
            raise ValueError(name)
        rows.append(
            {
                "id": hashlib.sha256(text.encode()).hexdigest()[:16],
                "group": name,
                "old": old,
                "new": new,
                "label": "MISSED" if passed else "CAUGHT",
                "messages": [{"role": "user", "content": text}],
            }
        )
    random.Random(847).shuffle(rows)
    return rows


if __name__ == "__main__":
    export(quiz(), sys.argv[1])
