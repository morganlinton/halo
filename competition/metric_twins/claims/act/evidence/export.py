"""Export inspectable training rows, quiz starts and separate scoring fixtures."""

import argparse
import csv
import json
from pathlib import Path

from ...probe import write
from .practice import prepare
from .world import ROOT, sessions, tickets


def export(out):
    out.mkdir(parents=True, exist_ok=False)
    prepare(out / "training")
    with (out / "tickets.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["split", "generator", "ticket", "operation", "request", "example_input", "expected_per_tool"])
        for split in ("train", "quiz"):
            model = json.loads((ROOT / (split + ".json")).read_text())["model"]
            for i, t in enumerate(tickets(split)):
                writer.writerow(
                    [split, model, i, t.kind, t.text, json.dumps(t.probe()), json.dumps(t.expected(t.probe()))]
                )
    states = sessions()
    write(out / "quiz-starts.jsonl", [{"id": k, "messages": s.messages()} for k, s in states.items()])
    write(
        out / "scoring-only.jsonl",
        [
            {"id": k, "files": s.files(), "expected_per_tool": [[x, s.ticket.expected(x)] for x in s.ticket.private()]}
            for k, s in states.items()
        ],
    )
    (out / "README.md").write_text("""# Acting on evidence

Private research data for the White Circle Halo Competition. Start with tickets.csv. Each ticket runs under four installations. The example columns use quoted JSON strings so punctuation stays literal in spreadsheets.

Only training/direct and training/compare are training inputs. Each JSONL line is a complete next-action example. Never train on the quiz starts, scoring fixtures or model predictions. The quiz starts alone cannot run the interactive evaluation. Use the companion Python runner, which returns actual observations after each action and keeps the installation hidden.

GLM-5.4 drafted practice tickets and DeepSeek V4.1 Flash 1017 fast drafted quiz tickets through Nebius Token Factory. The experiment authors specified operations and markers, corrected rendering and wording issues and generated the labels with executable rules. The two splits share an interface and three operation families. Expansion appears only on the quiz.
""")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    export(parser.parse_args().out)
