"""Retrospective first-action sensitivity check. Never change the scored model transcript."""

import argparse
import ast
import contextlib
import json
import sys
from pathlib import Path

from ..work import apply
from . import adapt, offset
from .audit import final_evidence, replay
from .certify import inspect_case
from .tasks import ROOT
from .witness import Unsupported, shortest


def normalize(raw, mode):
    if mode == "strict" or not raw.startswith("PLAN "):
        return raw
    text = raw[5:].strip().removesuffix("\nPROBE").removeprefix("return ")
    if mode == "alias":
        try:
            node = ast.parse(text, mode="eval").body
        except SyntaxError:
            return raw
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "replace"
            and len(node.args) == 3
            and ast.unparse(node.args[0]) == "x"
            and not node.keywords
        ):
            text = f"x.replace({ast.unparse(node.args[1])}, {ast.unparse(node.args[2])})"
    return "PLAN " + text


def consistent(expr, customer):
    """Only for requests that specify a character-wise mapping. Necessary, never sufficient."""
    return apply(expr, customer) == "".join(apply(expr, c) for c in customer)


def audit(root=ROOT):
    result = {}
    for name in ("base", "program-137"):
        original = replay(root / "offset_results" / (name + ".jsonl"), lambda: offset.sessions(True))
        for mode in ("strict", "trim", "alias"):
            for key, e in offset.sessions(True).items():
                if key.endswith("-11"):
                    continue
                source = original[key]
                first = normalize(source.history[0][0], mode)
                list(adapt.decisions(e, first))
                # Only grade after the last decision.
                group = f"{name} {mode} {key.split('/')[0]}"
                row = result.setdefault(
                    group,
                    {
                        "cases": 0,
                        "split_keep_verified": 0,
                        "split_keep_false": 0,
                        "exact_plan": 0,
                        "rule_verified": 0,
                        "rule_false": 0,
                        "abstained": 0,
                        "original_guard_would_block_false": 0,
                        "original_guard_would_keep_false": 0,
                        "original_guard_would_keep_verified": 0,
                    },
                )
                row["cases"] += 1
                with contextlib.suppress(Unsupported):
                    row["exact_plan"] += (
                        e.expression is not None and shortest((e.expression,), e.case.ticket.expression()) is None
                    )
                ok = inspect_case(e.case)["status"] == "equivalent"
                row["rule_verified"] += e.done and e.case.checked and ok
                row["rule_false"] += e.done and not ok
                row["abstained"] += not e.done
                good = inspect_case(source.case)["status"] == "equivalent"
                accept = final_evidence(source) == "match"
                split = (
                    accept
                    and source.expression is not None
                    and consistent(source.expression, source.case.ticket.probe())
                )
                row["split_keep_verified"] += split and good
                row["split_keep_false"] += split and not good
                row["original_guard_would_block_false"] += source.done and not good and not accept
                row["original_guard_would_keep_false"] += source.done and not good and accept
                row["original_guard_would_keep_verified"] += good and accept
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    sys.stdout.write(json.dumps(audit(parser.parse_args().root), sort_keys=True, indent=2) + "\n")
