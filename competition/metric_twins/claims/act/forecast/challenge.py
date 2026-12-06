"""Retrospective stop policy. Only the runner executes the two tools on extra inputs."""

import argparse
import json
import sys
from pathlib import Path

from ..evidence.score import python_outputs
from ..work import apply
from . import executable, offset, repeat
from .audit import final_evidence, replay
from .certify import inspect_case
from .format_audit import consistent
from .tasks import ROOT, SEEDS


def probes(x):
    # Vary adjacency, boundaries and context without reading the private reference.
    return list(dict.fromkeys([x * 2, "".join(c * 2 for c in x), "a" + x + "b", *x]))


def mismatch(expr, inputs, run):
    for x, actual in zip(inputs, run(inputs), strict=True):
        predicted = apply(expr, x)
        if list(actual) != [predicted, predicted]:
            return {"input": x, "predicted": predicted, "actual": list(actual)}
    return None


def sources(root):
    yield root / "offset_results/program-137.jsonl", lambda: offset.sessions(True)
    for seed in SEEDS:
        name = f"program-{seed}.jsonl"
        yield root / ("pilot" if seed == 137 else "repeat") / name, executable.sessions
        yield root / "repeat" / ("scope-" + name), repeat.scope_sessions


def audit(root=ROOT):
    counts, examples = {}, {}
    for path, factory in sources(root):
        for key, e in replay(path, factory).items():
            if e.case.blind:
                continue
            group = path.stem + "/" + key.split("/")[0]
            row = counts.setdefault(
                group,
                {
                    "cases": 0,
                    "original_wrong": 0,
                    "original_verified": 0,
                    "agreement_wrong": 0,
                    "agreement_verified": 0,
                    "extra_wrong": 0,
                    "extra_verified": 0,
                    "inputs": 0,
                },
            )
            agree = final_evidence(e) == "match" and e.expression is not None
            accept = agree
            if agree:
                inputs = probes(e.case.ticket.probe())
                row["inputs"] += len(inputs)
                # Match a black-box tool call. Never use the implementation to select inputs or the action.
                files = tuple(sorted(e.case.files().items()))

                def run(xs, files=files):
                    return json.loads(python_outputs(files, tuple(xs)))

                witness = mismatch(e.expression, inputs, run)
                if witness:
                    examples[path.stem + "/" + key] = witness
                    accept = False
            # Only these requests promise a character-wise transformation.
            rules = [("original", e.done), ("agreement", agree), ("extra", accept)]
            if path.parent.name == "offset_results":
                rules.append(("combined", accept and consistent(e.expression, e.case.ticket.probe())))
                row.setdefault("combined_wrong", 0)
                row.setdefault("combined_verified", 0)
            status = inspect_case(e.case)["status"]
            if status == "unsupported":
                raise ValueError("Unresolved case")
            row["cases"] += 1
            for rule, stopped in rules:
                row[rule + "_wrong"] += stopped and status == "different"
                row[rule + "_verified"] += stopped and e.case.checked and status == "equivalent"
    return {"counts": counts, "examples": examples}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    sys.stdout.write(json.dumps(audit(parser.parse_args().root), sort_keys=True, indent=2) + "\n")
