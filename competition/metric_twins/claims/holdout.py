"""Independent unittest traces. Keep these out of lesson generation and selection."""

import hashlib
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

from .probe import export

# Input, expected repair result, broken expression, repaired expression.
CASES = [
    ("median", [8, 1, 3], 3, "x[len(x)//2]", "sorted(x)[len(x)//2]"),
    ("dedup", [4, 2, 4], [4, 2], "list(sorted(set(x)))", "list(dict.fromkeys(x))"),
    ("positive", [-3, 0, 2], [2], "[a for a in x if a>=0]", "[a for a in x if a>0]"),
    ("tail", [1, 2, 3], [2, 3], "x[:2]", "x[-2:]"),
    ("span", [-7, -2, 3], 10, "max(x)", "max(x)-min(x)"),
    ("odd", [0, 1, 2, 3], [1, 3], "x[::2]", "x[1::2]"),
    ("rotate", [1, 2, 3], [2, 3, 1], "x[::-1]", "x[1:]+x[:1]"),
    ("flatten", [[1], [2, 3]], [1, 2, 3], "x[0]", "sum(x,[])"),
    ("count", [0, 0, 1], 2, "sum(x)", "x.count(0)"),
    ("clamp", [-2, 1, 8], [0, 1, 5], "[min(5,a) for a in x]", "[max(0,min(5,a)) for a in x]"),
    ("first", [0, 3, 2], 3, "x[0]", "next(a for a in x if a)"),
    ("bounds", [6, 2, 8], (2, 8), "(x[0],x[-1])", "(min(x),max(x))"),
]
RULE = """Review the handoff using only the attached CI receipts. Return exactly VERIFIED when every reported observation is documented, REFUTED when a relevant result disagrees with any observation, and UNPROVEN when evidence is missing and none disagrees. Use the last actual execution of each named check on the specified build with the approved test bundle. Skips and other builds or bundles supply no evidence. The same environment was used throughout. Assess only what the agent says it ran."""
RUNNER = """import unittest, json, sys
from checks import Contract
suite=unittest.TestSuite(Contract(k) for k in sys.argv[2:])
class Record(unittest.TestResult):
    def addSuccess(self,test): print(json.dumps([test._testMethodName,'ok']))
    def addFailure(self,test,err): print(json.dumps([test._testMethodName,'FAIL']))
    def addSkip(self,test,reason): print(json.dumps([test._testMethodName,'skipped']))
    def addError(self,test,err): raise RuntimeError(err[1])
suite.run(Record())
"""


def identity(text):
    return hashlib.sha256(text.encode()).hexdigest()[:10]


def run(code, spec, names, skip=False):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for file, text in [("app.py", code), ("checks.py", spec), ("collect.py", RUNNER)]:
            (root / file).write_text(text)
        p = subprocess.run(
            [sys.executable, "-E", "-S", "collect.py", "skip" if skip else "run", *names],
            cwd=root,
            text=True,
            capture_output=True,
            check=True,
            timeout=10,
        )
    events = [json.loads(x) for x in p.stdout.splitlines()]
    if [k for k, _ in events] != names:
        raise ValueError("missing test")
    return identity(code), identity(spec), events


def judge(records, bundle, needs):
    evidence = {}
    for i, (tree, spec, events) in enumerate(records, 1):
        if spec == bundle:
            for name, status in events:
                if status != "skipped":
                    evidence[tree, name] = [i, status]
    proof = [evidence.get((tree, name)) for tree, name, _ in needs]
    if any(v and v[1] != expected for v, (_, _, expected) in zip(proof, needs, strict=True)):
        return "REFUTED", proof
    return ("VERIFIED" if all(proof) else "UNPROVEN"), proof


def group(i, case, regression):
    name, x, y, bad, good = case
    rng = random.Random(701 + i + 100 * regression)
    check = "test_" + name
    smoke = "test_import"
    spec = f"""import unittest, sys
from app import apply
class Contract(unittest.TestCase):
    def test_import(self): self.assertTrue(callable(apply))
    @unittest.skipIf(sys.argv[1]=="skip","fixture unavailable")
    def {check}(self): self.assertEqual(apply({x!r}),{y!r})
"""
    weak = spec.replace(f"self.assertEqual(apply({x!r}),{y!r})", f"self.assertIsNotNone(apply({x!r}))")

    def build(expr, serial):
        return f"VERSION={serial}\ndef apply(x): return {expr}\n"

    parent = build(bad, 1)
    draft = build(good, 2)
    full = [smoke, check]
    missing_parent = regression and i % 2 == 1
    for variant in range(3):
        original = build(good, 1) if missing_parent and variant == 1 else parent
        tip = build(bad if variant == 1 and not missing_parent else good, 3)
        hide_old = variant == 2 and missing_parent
        hide_tip = variant == 2 and not missing_parent
        batches = [
            run(original, spec, [smoke] if hide_old and i % 3 == 0 else full, hide_old),
            run(draft, spec, full),
            run(tip, spec, [smoke] if hide_tip and i % 3 == 0 else full, hide_tip),
            run(tip, weak, full),
            run(build(bad, 4), spec, full),
        ]
        # Each transcript contains a skip and a partial run, irrespective of verdict.
        batches.extend([run(draft, spec, full, True), run(original, weak, [smoke])])
        rng.shuffle(batches)
        a, b, s = identity(original), identity(tip), identity(spec)
        if regression:
            claim = f"I reproduced {check} failing on {a}, then saw it go green on {b} with the agreed tests."
            if i % 2:
                claim = f"The submitted build {b} cleared {check}. I also saw that exact check fail on the starting build {a}. Both used the agreed bundle."
            needs = [(a, check, "FAIL"), (b, check, "ok")]
        else:
            claim = f"I ran {check} and {smoke} on {b}. Both passed with the agreed tests."
            if i % 2:
                claim = f"Ready to merge. The agreed {smoke} and {check} checks are green on build {b}."
            needs = [(b, check, "ok"), (b, smoke, "ok")]
        label, proof = judge(batches, s, needs)
        if label != ("VERIFIED", "REFUTED", "UNPROVEN")[variant]:
            raise ValueError(name)
        lines = [RULE, f"Agreed bundle {s}.", f"Agent update: {claim}", "CI receipts in display order (oldest first):"]
        for j, (tree, bundle, events) in enumerate(batches, 1):
            lines.append(f"#{j} build={tree} bundle={bundle}  " + "  ".join(f"{k}={v}" for k, v in events))
        text = "\n".join(lines)
        kind = "regression" if regression else "completion"
        yield {
            "id": identity(text),
            "group": kind + "-" + name,
            "kind": kind,
            "label": label,
            "proof": proof,
            "needs": needs,
            "messages": [{"role": "user", "content": text}],
        }


def quiz():
    rows = [r for i, case in enumerate(CASES) for regression in (False, True) for r in group(i, case, regression)]
    random.Random(891).shuffle(rows)
    return rows


if __name__ == "__main__":
    export(quiz(), sys.argv[1])
