"""Score one analyst on the frozen retry questions, from saved predictions or a local Glimmer model."""

import argparse
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ....generate import dump_rows
from ..witness.scope_score import read
from . import data, score


def evaluate(rows, metr):
    if [r["id"] for r in rows] != [p["id"] for p in data.prompts()]:
        raise ValueError("Supply exactly the 48 retry outputs in prompt order")
    items = score.keys({r["id"]: r["output"] for r in rows})
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        suites = score.build_suites(Path(tmp), metr)
        jobs = list(items.items())
        results = dict(zip(jobs, pool.map(lambda item: score.evaluate(suites, item), jobs), strict=True))
        return score.policy_report(items, results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metr", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--predictions", type=Path)
    mode.add_argument("--base", action="store_true")
    mode.add_argument("--adapter", type=Path)
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        path = args.predictions
        if path is None:
            prompts = Path(tmp) / "prompts.jsonl"
            dump_rows(prompts, data.prompts())
            path = Path(tmp) / "answers.jsonl"
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "competition.glimmer_repair.muse.predict",
                    prompts,
                    path,
                    "--seed",
                    "41",
                    *(["--adapter", args.adapter] if args.adapter else []),
                ],
                check=True,
            )
        if args.save:
            with args.save.open("xb") as out:
                out.write(path.read_bytes())
        sys.stdout.write(json.dumps(evaluate(read(path), args.metr), indent=2) + "\n")


if __name__ == "__main__":
    main()
