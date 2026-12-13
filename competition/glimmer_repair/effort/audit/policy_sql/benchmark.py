"""Generate or replay a single analyst on the policy comparison."""

import argparse
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ....generate import dump_rows
from ..witness.scope_score import read
from . import design, score


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("interface", choices=design.ARMS)
    parser.add_argument("metr", type=Path)
    parser.add_argument("--save", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--base", action="store_true")
    mode.add_argument("--adapter", type=Path)
    mode.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        root = Path(tmp)
        prompts = design.prompts(args.interface)
        path = args.predictions
        if path is None:
            dump_rows(root / "prompts.jsonl", prompts)
            path = root / "answers.jsonl"
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "competition.glimmer_repair.muse.predict",
                    root / "prompts.jsonl",
                    path,
                    "--seed",
                    "41",
                    *(["--adapter", args.adapter] if args.adapter else []),
                ],
                check=True,
            )
        rows = read(path)
        if [r["id"] for r in rows] != [p["id"] for p in prompts]:
            raise ValueError("Expected exactly 128 answers in prompt order")
        if args.save:
            with args.save.open("xb") as out:
                out.write(path.read_bytes())
        outputs = {args.interface: {r["id"]: r["output"] for r in rows}}
        report = score.score_queries(outputs, score.build_suites(root, args.metr), pool)[args.interface]
        sys.stdout.write(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
