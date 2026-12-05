"""Score original Glimmer or any compatible adapter on the routing audit, one prompt style at a time."""

import argparse
import json
import sys
from pathlib import Path

from ...evaluate import score
from ..reserved import predict
from .report import answers, checked


def evaluate(root, mode, adapter):
    tasks = checked(root)
    output = root / "predictions.jsonl"
    (root / "prompts.jsonl").write_bytes((root / (mode + ".jsonl")).read_bytes())
    predict(root, output, adapter, 41)
    result = score(root, tasks, answers(tasks, output))
    (root / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    return result["summary"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--prompt", choices=["plain", "worked"], required=True)
    arm = parser.add_mutually_exclusive_group(required=True)
    arm.add_argument("--base", action="store_true")
    arm.add_argument("--adapter", type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(evaluate(args.output, args.prompt, args.adapter), indent=2) + "\n")
