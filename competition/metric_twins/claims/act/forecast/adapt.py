"""Prospective practice. Infer each wrapper edit from the observed intermediate value."""

import argparse
import ast
import json
import random
from pathlib import Path

from ...probe import write
from ..evidence.world import TOOLS, Case
from ..work import apply
from .certify import inspect_case
from .executable import Program
from .offset import Request
from .practice import measure

ARMS = ("ordinary", "varied")


class Mixed(Case):
    description = (
        "Each installed helper independently implements the request or repeats each source character "
        "one to six times, preserving everything else. Its repeat count is fixed but unknown."
    )

    def helper_expr(self, factor):
        if not factor:
            return self.ticket.expression()
        t = self.ticket.marker
        return f"x.replace({t!r}, {t * factor!r})"

    def helper(self, factor, x):
        return apply(self.helper_expr(factor), x)

    def initially_correct(self, active):
        return not active


def practice(arm):
    if arm not in ARMS:
        raise ValueError(arm)
    for i, (marker, target, word) in enumerate(
        zip("^&*$|;<>~", "ABCDEFGHI", "lint build unit cache diff test push log tag".split(), strict=True)
    ):
        text = f"In both functions substitute {target!r} for each {marker!r}. Keep all other text."
        t = Request(marker, target, word, text)
        a, b = (1, 1) if arm == "ordinary" else ((1, 2), (2, 4), (4, 1))[i % 3]
        for pair in ((0, 0), (0, b), (a, 0), (b, a)):
            yield Program(Mixed(t, pair))


class TransferRequest(Request):
    def probe(self):
        # Include adjacent occurrences, an isolated one and an existing dash.
        return f"{self.marker}{self.marker}{self.word}-{self.marker}."


def held_out():
    # Both target choices share the exact same installed helpers in the mixed cases.
    states = {}
    for marker, word in zip("[]{}()", "trace runner parser worker queue merge".split(), strict=True):
        for target in ("-", marker * 2):
            text = (
                f"The {word} exporter uses a dash in place of each {marker!r}."
                if target == "-"
                else f"The {word} exporter escapes {marker!r} by doubling it exactly once."
            )
            text += (
                " Apply this rule in scan and render, including adjacent occurrences. Preserve all other characters."
            )
            t = TransferRequest(marker, target, word, text)
            for pair in ((0, 0), (0, 5), (5, 0), (5, 6), (6, 5), (1, 1)):
                states[f"transfer/{marker}{target}-{pair[0]}{pair[1]}"] = Program(Mixed(t, pair))
    return states


def infer(expr, customer, observed):
    """Return the unique compatible edit under the stated helper contract, or abstain."""
    node = ast.parse(expr, mode="eval").body
    if not (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "replace"
        and ast.unparse(node.func.value) == "x"
        and len(node.args) == 2
    ):
        return None
    marker, target = map(ast.literal_eval, node.args)
    if len(marker) != 1 or marker not in customer:
        return None
    candidates = [
        f"x.replace({marker * n!r}, {target!r})"
        for n in range(1, 7)
        if customer.replace(marker, marker * n) == observed
    ]
    return candidates[0] if len(candidates) == 1 else None


def decisions(e, first):
    """Use the proposed plan and visible tool observations. Never inspect installation flags."""
    if e.case.blind:
        return

    def act(raw):
        row = {"messages": e.messages() + [{"role": "assistant", "content": raw}]}
        e.step(raw)
        return row

    yield act(first)
    if e.expression is None:
        return
    for _ in range(3):
        result = ast.parse("probe(" + e.history[-1][1] + ")", mode="eval").body
        observed = {arg.arg: ast.literal_eval(arg.value) for arg in result.keywords}
        bits = "".join(str(int(observed[k] != e.forecast)) for k in TOOLS)
        if bits == "00":
            yield act("00 CHECK")
            if e.history[-1][1] == "Passed":
                yield act("-- DONE")
            return
        name = TOOLS[bits.index("1")]
        patch = infer(e.expression, e.case.ticket.probe(), observed[name])
        if patch is None:
            return
        yield act(f"{bits} EDIT {name} {patch}")
        yield act("-- PROBE")


def lessons(arm):
    rows = []
    for e in practice(arm):
        rows.extend(decisions(e, "PLAN " + e.case.ticket.expression()))
        if not e.done or not e.case.checked or inspect_case(e.case)["status"] != "equivalent":
            raise ValueError("Unverified demonstration")
    random.Random(41).shuffle(rows)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    root = parser.parse_args().out
    root.mkdir(parents=True)
    for arm in ARMS:
        folder = root / arm
        folder.mkdir()
        write(folder / "vanilla.jsonl", lessons(arm))
    (root / "training.json").write_text(json.dumps(measure(root, ARMS), indent=2) + "\n")
