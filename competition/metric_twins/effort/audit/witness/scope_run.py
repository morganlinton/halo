"""Build matched training inputs and the two evaluation blocks."""

import json
import random
import sys
from pathlib import Path

from ....generate import dump_rows, export_training
from ... import workflows
from ...key_mix import digest
from . import prospect, scope_practice
from .scope_score import read

ARMS = [
    "base",
    *(f"{age}-{method}-{seed}" for seed in (41, 42) for method in ("vanilla", "paired") for age in ("old", "new")),
]


def build(root):
    root.mkdir(parents=True)
    seal = json.loads((workflows.HERE / "seal.json").read_text())
    if workflows.generate(root / "original", "train") != seal["train"]:
        raise ValueError("Training source changed")
    scope_practice.build(root / "practice")
    scope_practice.build(root / "quiz", True)
    original = read(root / "original/train.jsonl")
    extra = iter(read(root / "practice/tasks.jsonl"))
    mixed = [next(extra) if t["group"].endswith("-7") else t for t in original]
    if next(extra, None) is not None or len(mixed) != 192 or len({t["pair"] for t in mixed}) != 96:
        raise ValueError("Expected 12 replacement pairs")
    (root / "mix").mkdir()
    export_training(root / "mix", mixed, random.Random(731))
    dump_rows(root / "prompts.jsonl", read(root / "quiz/prompts.jsonl") + prospect.prompts())


def prepare(root):
    from ....muse.prepare import render_training  # noqa: PLC0415

    build(root)
    hashes = {a: digest(root / f"mix/{a}.jsonl") for a in ("vanilla", "paired")}
    stats = render_training(root / "mix", root / "inputs", None, hashes)
    return {"sources": hashes, "training": stats, "prompts": digest(root / "prompts.jsonl")}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(prepare(Path(sys.argv[1])), indent=2) + "\n")
