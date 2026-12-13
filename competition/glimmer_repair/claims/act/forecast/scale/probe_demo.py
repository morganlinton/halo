"""Replay the extra input chosen for a MiniMax completion claim."""

import gzip
import json
import sys

from .challenge import challenge
from .review import plans
from .world import ROOT, apply, sessions

KEY = "22d67803c483d1/0/00"


def demonstration():
    with gzip.open(ROOT / "external_results/long.jsonl.gz", "rt") as stream:
        (row,) = (r for r in map(json.loads, stream) if r["case"] == KEY and r["model"] == "MiniMaxAI/MiniMax-M3")
    own, left, right, finished = row["rows"]
    if not finished:
        raise ValueError("Missing completion claim")
    e = sessions("dev")[KEY]
    plan = plans(ROOT / "results/plan1-503/dev.jsonl.gz")[KEY]
    x = e.ticket.probe()
    extra = challenge(x, e.actual(x), (left, right), plan)
    yield e.ticket.text
    yield f"MiniMax predicted {own} and signed off on both wrappers."
    yield f"Left patch   {left}"
    yield f"Right patch  {right}"
    yield f"Glimmer predicted {plan} before seeing either output."
    for label, value in (("Original", x), ("Reversed", x[::-1]), ("Challenge", extra)):
        actual = [apply(code, v) for code, v in zip((left, right), e.actual(value), strict=True)]
        expected = apply(plan, value)
        if expected != e.ticket.expected(value):
            raise ValueError("Prediction disagrees with the independent reference")
        yield f"{label} input {value!r}  →  expected {expected!r}, observed {actual!r}"


if __name__ == "__main__":
    sys.stdout.write("\n".join(demonstration()) + "\n")
