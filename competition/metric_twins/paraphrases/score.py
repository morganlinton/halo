"""Score all pilot arms against the frozen development data."""

import argparse
import hashlib
import json
from pathlib import Path

from ..spending import fingerprint
from ..wording_control.quiz import summarize


def reports(dev, predictions, output, seed=41, exposures=("repeat", "rephrase"), *, arms=None):
    seal = json.loads(Path(__file__).with_name("seal.json").read_text())["dev"]
    if (dev / "test.jsonl").read_bytes() != (dev / "dev.jsonl").read_bytes():
        raise ValueError("Development task export differs from the sealed records")
    if (
        fingerprint(dev, "dev") != seal["quiz"]
        or hashlib.sha256((dev / "prompts.jsonl").read_bytes()).hexdigest() != seal["prompts"]
    ):
        raise ValueError("Development inputs differ from the frozen study")
    if arms is None:
        arms = [f"{exposure}-{arm}" for exposure in exposures for arm in ("vanilla", "paired")]
    models = ["base", *(f"{arm}-{seed}" for arm in arms)]
    results = {name: summarize(dev, predictions / (name + ".jsonl")) for name in models}
    output.mkdir(parents=True, exist_ok=False)
    for name, report in results.items():
        (output / f"{name}-score.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dev", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, default=41)
    args = parser.parse_args()
    reports(args.dev, args.predictions, args.output, args.seed)
