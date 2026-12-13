"""Run the frozen comparison in one Halo image with six local adapter directories."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from .comparison import RUNS, compare
from .grade import grade
from .rehearse import CONFIG_SHA, digest
from .workflows import HERE, generate


def settings(run):
    if run not in RUNS:
        raise ValueError("Unknown comparison run")
    name, _, seed = run.partition("-repeat-")
    return name, int(seed or 41)


def verify(folder):
    hashes = {}
    for name in sorted({settings(r)[0] for r in RUNS} - {"base"}):
        expected = (HERE / "results/training" / name / "adapter.sha256").read_text().split()[0]
        weights = folder / name / "adapter_model.safetensors"
        if digest(weights) != expected or digest(weights.with_name("adapter_config.json")) != CONFIG_SHA:
            raise ValueError(f"Wrong adapter files for {name}")
        hashes[name] = expected
    return hashes


def prepare(root):
    if generate(root, "test") != json.loads((HERE / "seal.json").read_text())["test"]:
        raise ValueError("Changed reserved data")
    if digest(root / "prompts.jsonl") != (HERE / "reserved.sha256").read_text().split()[0]:
        raise ValueError("Changed reserved prompts")


def predict(root, output, adapter, seed):
    cmd = [
        sys.executable,
        "-m",
        "competition.glimmer_repair.muse.predict",
        str(root / "prompts.jsonl"),
        str(output),
        "--seed",
        str(seed),
    ]
    if adapter is not None:
        cmd.extend(["--adapter", str(adapter)])
    subprocess.run(cmd, check=True)


def run(root, adapters):
    hashes = verify(adapters)
    prepare(root)
    (root / "weights.json").write_text(json.dumps(hashes, indent=2) + "\n")
    for label in RUNS:
        name, seed = settings(label)
        predict(root, root / (label + ".jsonl"), None if name == "base" else adapters / name, seed)
    report = compare(root, root, "test")
    (root / "report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--comparison", type=Path, help="Directory containing all six original adapters")
    mode.add_argument("--base", action="store_true")
    mode.add_argument("--adapter", type=Path, help="Score one local adapter")
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    if args.comparison:
        if args.seed is not None:
            parser.error("Comparison seeds are fixed")
        run(args.output, args.comparison)
    else:
        prepare(args.output)
        answers = args.output / "answers.jsonl"
        predict(args.output, answers, args.adapter, 41 if args.seed is None else args.seed)
        result = grade(args.output, answers, "test")
        (args.output / "report.json").write_text(json.dumps(result, indent=2) + "\n")
        sys.stdout.write(json.dumps(result["summary"], indent=2) + "\n")
