"""Replay a mechanical policy using only the first generated program and visible feedback."""

import argparse
import ast
import json
import sys
from pathlib import Path

from ..evidence.world import TOOLS
from . import executable, offset, repeat
from .audit import read, replay
from .certify import inspect_case
from .tasks import ROOT, SEEDS, reference
from .witness import Unsupported, shortest


def simplify(expr):
    class Identity(ast.NodeTransformer):
        def visit_Call(self, node):
            node = self.generic_visit(node)
            if (
                isinstance(node.func, ast.Attribute)
                and node.func.attr == "replace"
                and len(node.args) == 2
                and all(isinstance(a, ast.Constant) for a in node.args)
                and node.args[0].value == node.args[1].value
            ):
                return node.func.value
            return node

    return ast.unparse(Identity().visit(ast.parse(expr, mode="eval")))


def copy_patch(e, first, drop_identity=False):
    e.step(first)
    if e.expression is None or e.case.blind:
        return False
    # Parse only the public observation. No evaluator, ticket oracle or installation flags.
    result = e.history[0][1]
    # Compare the repr of each output. Strings may themselves contain commas.
    node = ast.parse("probe(" + result + ")", mode="eval").body
    observed = {arg.arg: ast.literal_eval(arg.value) for arg in node.keywords}
    if set(observed) != set(TOOLS):
        raise ValueError("Unexpected observation")
    for name in TOOLS:
        if observed[name] != e.forecast:
            expr = simplify(e.expression) if drop_identity else e.expression
            e.step(f"-- EDIT {name} {expr}")
    e.step("-- PROBE")
    if e.history[-1][1] != f"scan={e.forecast!r}, render={e.forecast!r}":
        return False
    e.step("-- CHECK")
    if e.history[-1][1] != "Passed":
        return False
    e.step("-- DONE")
    return True


def analyze(path, factory):
    runs = replay(path, factory)
    controls = factory()
    simplified = factory()
    result = {}
    for k, original in runs.items():
        if original.case.blind:
            continue
        e = controls[k]
        accepted = copy_patch(e, original.history[0][0])
        reduced = simplified[k]
        reduced_done = copy_patch(reduced, original.history[0][0], True)
        # The policy has finished. Only now consult the specification.
        exact = inspect_case(e.case)["status"] == "equivalent"
        model_exact = inspect_case(original.case)["status"] == "equivalent"
        c = result.setdefault(
            k.split("/")[0],
            {
                "tasks": 0,
                "exact_plan": 0,
                "model_verified": 0,
                "copy_verified": 0,
                "simplified_verified": 0,
                "simplified_false": 0,
                "copy_false": 0,
                "copy_abstained": 0,
                "same_final_code": 0,
                "same_behavior": 0,
            },
        )
        c["tasks"] += 1
        c["model_verified"] += original.done and original.case.checked and model_exact
        reduced_exact = inspect_case(reduced.case)["status"] == "equivalent"
        c["simplified_verified"] += reduced_done and reduced_exact
        c["simplified_false"] += reduced_done and not reduced_exact
        c["copy_verified"] += accepted and exact
        c["copy_false"] += accepted and not exact
        c["copy_abstained"] += not accepted
        c["same_final_code"] += original.case.code == e.case.code
        try:
            c["exact_plan"] += e.expression is not None and shortest((e.expression,), reference(e.case)) is None
            c["same_behavior"] += all(shortest((e.case.code[t],), original.case.code[t]) is None for t in TOOLS)
        except Unsupported:
            pass
    return result


def analyze_all(root):
    rows = {}
    for seed in SEEDS:
        name = f"program-{seed}"
        first = root / ("pilot" if seed == 137 else "repeat") / (name + ".jsonl")
        rows[name] = {
            **analyze(first, executable.sessions),
            **analyze(root / "repeat" / ("scope-" + name + ".jsonl"), repeat.scope_sessions),
        }
    p = root / "offset_results/program-137.jsonl"
    if p.exists():
        rows["offset"] = analyze(p, lambda: offset.sessions(True))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    result = analyze_all(args.root)
    path = args.root / "results/copy-control.json"
    if args.record and not path.exists():
        path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    if read(path) != result:
        raise ValueError("Copy control changed")
    sys.stdout.write(json.dumps(result) + "\n")
