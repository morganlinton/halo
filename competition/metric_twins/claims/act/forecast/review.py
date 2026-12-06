"""Apply an independent first prediction to a different agent's saved final code."""

import argparse
import ast
import json
import sys
from pathlib import Path

from ..evidence.score import python_outputs
from ..work import apply
from . import challenge, executable, offset, repeat, scope
from .audit import replay
from .certify import inspect_case
from .format_audit import consistent, normalize
from .tasks import ROOT, SEEDS, sessions

ARMS = ("direct", "compare", "predict")


def strings(expr):
    for node in ast.walk(ast.parse(expr, mode="eval")):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value:
            yield node.value


def literals(expr):
    for t in strings(expr):
        yield from (t * 2, t + "a", "a" + t, "a" + t + "b")


def overlaps(expr):
    for t in strings(expr):
        for i in range(1, len(t)):
            yield t[:i] + t + t[i:]


def plan(e, follow):
    if not follow:
        return e.expression
    first = normalize(e.history[0][0], "alias")
    if not first.startswith("PLAN "):
        return None
    expr = first[5:].strip()
    try:
        apply(expr, e.case.ticket.probe())
    except (ValueError, SyntaxError):
        return None
    return expr


def review(expr, x, checked, characterwise, run, follow=False):
    if not checked or not expr:
        return 0, 0
    seen = set()
    for level, candidates in enumerate(([x], challenge.probes(x), literals(expr))):
        inputs = list(dict.fromkeys(v for v in candidates if v not in seen))
        seen.update(inputs)
        if inputs and challenge.mismatch(expr, inputs, run):
            return level, len(seen)
    if characterwise and not consistent(expr, x):
        return 2, len(seen)
    if follow:
        inputs = list(dict.fromkeys(v for v in overlaps(expr) if v not in seen))
        seen.update(inputs)
        if not inputs or not challenge.mismatch(expr, inputs, run):
            return 4, len(seen)
    return 3, len(seen)


def batches(root, base):
    reloads = root / "offset_results/rehearsal"
    for seed in SEEDS:
        name = f"program-{seed}.jsonl"
        first = replay(
            reloads / "first-base.jsonl" if base else root / ("pilot" if seed == 137 else "repeat") / name,
            executable.sessions,
        )
        second = replay(
            reloads / "scope-base.jsonl" if base else root / "repeat" / ("scope-" + name), repeat.scope_sessions
        )
        for arm in ARMS:
            name = f"{arm}-{seed}"
            path = root / "results"
            follow = path / "follow"
            yield name, first, replay((follow if arm == "direct" else path) / (name + ".jsonl"), sessions)
            yield name, second, replay(follow / ("scope-" + name + ".jsonl"), scope.sessions)
    path = root / "offset_results"
    plans = replay(path / ("base.jsonl" if base else "program-137.jsonl"), lambda: offset.sessions(True))
    for arm in ARMS:
        yield arm + "-137", plans, replay(path / (arm + "-137.jsonl"), lambda: offset.sessions(False))


def audit(root=ROOT, control="original"):
    follow = control != "original"
    stages = ("original", "single", "nearby", "full") + (("overlap",) if follow else ())
    counts = {}
    for name, plans, attempts in batches(root, control == "base"):
        if attempts.keys() != plans.keys():
            raise ValueError("Unmatched attempts")
        for key, e in attempts.items():
            suite, ticket = key.split("/")
            if e.case.blind:
                continue
            t = e.case.ticket
            if t != plans[key].case.ticket:
                raise ValueError("Different request")
            variants = {suite: plan(plans[key], follow)}
            if suite == "reverse":
                i, ab = ticket.split("-")
                variants["swapped"] = plan(plans[f"reverse/{int(i) ^ 1:02}-{ab}"], follow)
            files = tuple(sorted(e.case.files().items()))

            def run(xs, files=files):
                return json.loads(python_outputs(files, tuple(xs)))

            for condition, expr in variants.items():
                row = counts.setdefault(
                    name + "/" + condition,
                    {
                        "attempts": 0,
                        "timeouts": 0,
                        "inputs": 0,
                        **{f"{stage}_{outcome}": 0 for stage in stages for outcome in ("wrong", "verified")},
                    },
                )
                if follow:
                    row["available_plan"] = row.get("available_plan", 0) + int(bool(expr))
                row["attempts"] += 1
                if not e.done:
                    row["timeouts"] += 1
                    continue
                level, cost = review(expr, t.probe(), e.case.checked, suite in ("plain", "tripled"), run, follow)
                row["inputs"] += cost
                status = inspect_case(e.case)["status"]
                if status == "unsupported":
                    raise ValueError("Unresolved final code")
                for i, stage in enumerate(stages):
                    row[stage + "_wrong"] += level >= i and status == "different"
                    row[stage + "_verified"] += level >= i and e.case.checked and status == "equivalent"
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--control", choices=("original", "base", "trained"), default="original")
    args = parser.parse_args()
    sys.stdout.write(json.dumps(audit(args.root, args.control), sort_keys=True, indent=2) + "\n")
