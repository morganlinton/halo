"""Build a private, offline evidence preview from the recorded held-out comparison."""

import argparse
import json
import shutil
import tempfile
from collections import defaultdict
from pathlib import Path

from .comparison import RUNS, SEEDS
from .replay import build
from .reserved import prepare
from .workflows import HERE


def example(events):
    tickets = defaultdict(list)
    for model, effort, issue, attempt, passed, *_ in events:
        if (model, effort) == ("Finch", "high"):
            if attempt != len(tickets[issue]) + 1 or passed not in (0, 1):
                raise ValueError("Unexpected attempt history")
            tickets[issue].append(passed)
    counts = (
        sum(map(len, tickets.values())),
        len(tickets),
        sum(map(sum, tickets.values())),
        sum(map(any, tickets.values())),
    )
    if counts != (15, 7, 4, 4):
        raise ValueError("The recorded example changed")
    return tickets


def show(output):
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    evidence = HERE / "held_out"
    report = json.loads((evidence / "report.json").read_text())
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root, site = Path(tmp) / "quiz", Path(tmp) / "site"
        prepare(root)
        site.mkdir()
        files = [evidence / (label + ".jsonl") for label in RUNS if "-repeat-" not in label]
        pairs = build(root, files, site / "explorer.html", "test")
        scores = {}
        for path in files:
            scored = sum(
                all(r["correct"] for q in pair.values() for r in q["models"][path.stem]["results"].values())
                for pair in pairs.values()
            )
            if scored != report["runs"][path.stem]["answerable_pair_accuracy"]["correct"]:
                raise ValueError("Explorer disagrees with the archived score")
            scores[path.stem] = scored
        question = next(iter(pairs["test-campaign-0-rate"].values()))
        data = {
            "tickets": example(question["logs"]["mixed"]["events"]),
            "scores": [[s, scores[f"vanilla-{s}"], scores[f"paired-{s}"]] for s in SEEDS],
        }
        template = (HERE / "showcase/index.html").read_text()
        payload = json.dumps(data).replace("<", r"\u003c")
        (site / "index.html").write_text(template.replace("/*EVIDENCE*/", payload))
        shutil.copyfile(HERE / "showcase/README.md", site / "README.md")
        site.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    show(parser.parse_args().output)
