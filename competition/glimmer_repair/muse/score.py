"""Score base Glimmer or an adapter on the generated spending corpus inside the Halo image."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from ..evaluate import cohort, score
from ..questions import messages


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--split", choices=("probe", "dev", "test"), default="dev")
    parser.add_argument("--adapter")
    parser.add_argument("--seed", type=int, default=41)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    tasks = cohort(args.corpus, args.split)
    prompts, predictions = (args.output / name for name in ("prompts.jsonl", "predictions.jsonl"))
    with prompts.open("w") as dest:
        for task in tasks:
            print(json.dumps({"id": task["id"], "messages": messages(task)}), file=dest)
    command = [
        sys.executable,
        "-m",
        "competition.glimmer_repair.muse.predict",
        str(prompts),
        str(predictions),
        "--seed",
        str(args.seed),
    ]
    if args.adapter:
        command.extend(["--adapter", args.adapter])
    subprocess.run(command, check=True)
    answers = [json.loads(line) for line in predictions.read_text().splitlines()]
    assert [row["id"] for row in answers] == [task["id"] for task in tasks]
    report = score(args.corpus, tasks, {row["id"]: row["output"] for row in answers})
    (args.output / "score.json").write_text(json.dumps(report, indent=2) + "\n")
    sys.stdout.write(json.dumps(report["summary"], indent=2) + "\n")


if __name__ == "__main__":
    main()
