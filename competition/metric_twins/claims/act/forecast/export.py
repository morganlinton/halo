"""Export readable practice, prompts and a separate answer key outside the repository."""

import argparse
import csv
import json
from pathlib import Path

from . import executable, scope
from .follow import ALL
from .practice import prepare
from .tasks import sessions


def export(root, program):
    root.mkdir(parents=True)
    prepare(root / "training", ALL)
    if program:
        path = root / "training/program"
        path.mkdir()
        from ...probe import write  # noqa: PLC0415

        write(path / "vanilla.jsonl", executable.lessons())
    with (
        (root / "tickets.csv").open("w", newline="") as tickets,
        (root / "prompts.jsonl").open("w") as prompts,
        (root / "grading-only.jsonl").open("w") as grading,
    ):
        writer = csv.writer(tickets)
        writer.writerow(["suite", "ticket", "request", "input"])
        for key, e in {**sessions(), **scope.sessions()}.items():
            s = e.case
            t = s.ticket
            x = t.probe()
            if key.endswith("-00"):
                writer.writerow([*key[:-3].split("/"), t.text, x])
            prompts.write(json.dumps({"id": key, "messages": e.messages()}) + "\n")
            checks = [(v, t.expected(v)) for v in [x, *t.private()]]
            grading.write(json.dumps({"id": key, "initial_files": s.files(), "checks": checks}) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--program", action="store_true")
    args = parser.parse_args()
    export(args.out, args.program)
