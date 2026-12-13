"""Build only training conversations and development prompts."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

from ..muse.prepare import render_training
from .workflows import HERE, generate


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(root, tokenizer=None):
    seal = json.loads((HERE / "seal.json").read_text())
    for split in ("train", "dev"):
        if generate(root / split, split) != seal[split]:
            raise ValueError(f"Changed {split} examples")
    train = root / "train"
    inputs = root / "inputs"
    stats = render_training(train, inputs, tokenizer, {a: digest(train / f"{a}.jsonl") for a in ("vanilla", "paired")})
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        expected, name = line.split()
        if digest((root / "dev" if name == "prompts.jsonl" else inputs) / name) != expected:
            raise ValueError(f"Changed {name}")
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--tokenizer")
    args = parser.parse_args()
    sys.stdout.write(json.dumps(prepare(args.root, args.tokenizer), indent=2) + "\n")
