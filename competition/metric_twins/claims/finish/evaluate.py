"""Run one model against fresh copies of a frozen panel in the pinned GPU image."""

import argparse
import json
from pathlib import Path

from ..probe import write
from ..score import read
from .data import ORDERS, prompt, quiz
from .delivery import delivery
from .field import field
from .repair import repair
from .score import grade


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--order", choices=ORDERS, required=True)
    parser.add_argument("--adapter", type=Path)
    parser.add_argument("--panel", choices=("scope", "git", "field", "repair"), default="scope")
    parser.add_argument("--reason", action="store_true", help="Also allow internal reasoning before the answer")
    args = parser.parse_args()
    from ...effort.audit.prompt_check.channel.predict import main as predict  # noqa: PLC0415

    tasks = {"git": delivery, "scope": quiz, "field": field, "repair": repair}[args.panel]()
    args.out.mkdir(parents=True)
    questions = args.out / "questions.jsonl"
    answers = args.out / "answers.jsonl"
    write(questions, [{"id": t["id"], "messages": prompt(t, args.order)} for t in tasks])
    predict(questions, answers, args.adapter, 1024, direct_only=not args.reason)
    rows = read(answers)
    scores = {
        mode: grade(tasks, [r for r in rows if r["id"].startswith(mode + "/")], args.order, mode)
        for mode in (("direct", "free") if args.reason else ("direct",))
    }
    (args.out / "scores.json").write_text(json.dumps(scores, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
