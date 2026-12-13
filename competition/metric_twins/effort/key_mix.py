"""Matched replacement experiment on the frozen development quiz."""

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

from ..generate import dump_rows, export_training
from ..questions import messages
from . import keys, workflows
from .grade import rows
from .wording import variants

GLOSSARY = {
    "issues": "issue_ref identifies an issue within a codebase. ticket_key links attempts to the ticket record. Several attempts can share a ticket.",
    "outcomes": "problem identifies an issue within a repository. call_key links to a shared verdict record. Different issues and attempts can share the same verdict.",
}
HERE = Path(__file__).parent


def cohorts(dev):
    changed = variants(dev)
    tasks = {t["id"]: t for t in rows(dev / "dev.jsonl")}
    original = [tasks[r["id"]] for r in rows(dev / "prompts.jsonl")]
    glossary = [
        dict(t, id="glossary/" + t["id"], schema=t["schema"] + " " + GLOSSARY[t["schema_family"]]) for t in original
    ]
    return {"original": original, "wording": changed, "glossary": glossary}


def build(root):
    seal = json.loads((HERE / "seal.json").read_text())
    for split in ("train", "dev"):
        if workflows.generate(root / split, split) != seal[split]:
            raise ValueError("Changed source split")
    source = rows(root / "train/train.jsonl")
    additions = iter(keys.generate(root / "practice"))
    mixed = [next(additions) if t["group"].endswith("-7") else t for t in source]
    if next(additions, None) is not None or len(mixed) != 192 or sum(t["topic"] == "identity" for t in mixed) != 24:
        raise ValueError("Unexpected replacement count")
    (root / "mix").mkdir()
    export_training(root / "mix", mixed, random.Random(731))
    dump_rows(root / "mix/ids.jsonl", [{"id": t["id"]} for t in mixed])
    groups = cohorts(root / "dev")
    for name, tasks in [("prompts", sum(groups.values(), [])), ("glossary", groups["glossary"])]:
        dump_rows(root / f"{name}.jsonl", [{"id": t["id"], "messages": messages(t)} for t in tasks])


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(root, tokenizer):
    from ..muse.prepare import render_training  # noqa: PLC0415

    build(root)
    arms = ("vanilla", "paired")
    stats = render_training(
        root / "mix", root / "inputs", tokenizer, {a: digest(root / f"mix/{a}.jsonl") for a in arms}
    )
    files = ["inputs/vanilla.jsonl", "inputs/paired.jsonl", "prompts.jsonl", "glossary.jsonl", "mix/ids.jsonl"]
    return {"training": stats, "sha256": {f: digest(root / f) for f in files}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--tokenizer")
    args = parser.parse_args()
    manifest = prepare(args.root, args.tokenizer)
    lock = HERE / "key_mix.json"
    if lock.exists() and json.loads(lock.read_text()) != manifest:
        raise ValueError("Experiment inputs changed")
    sys.stdout.write(json.dumps(manifest, indent=2) + "\n")
