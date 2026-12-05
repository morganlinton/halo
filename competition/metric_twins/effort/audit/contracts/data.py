"""Build the same shuffled lessons for all three forms of supervision."""

import hashlib
import json
import random
import sys
from pathlib import Path

from ....generate import dump_rows
from ... import workflows
from ..cell import field
from ..witness.scope_score import read
from .design import ALTERNATE, QUIZ, QUIZ_WORDS, TRAIN, TRAIN_RULES, TRAIN_WORDS, query

ARMS = ("direct", "neutral", "contract")


def prompts():
    return [
        {"id": f"new/{i}/{j}/{s}", "messages": [{"role": "user", "content": layout.prompt(q, True)}]}
        for i, layout in enumerate(QUIZ)
        for j, pair in enumerate(QUIZ_WORDS)
        for s, q in enumerate(pair)
    ]


def build(root):
    root.mkdir(parents=True)
    seal = json.loads((workflows.HERE / "seal.json").read_text())
    for split in ("train", "dev"):
        if workflows.generate(root / split, split) != seal[split]:
            raise ValueError(split)
    old = read(root / "train/vanilla.jsonl")
    more = prompts() + [
        dict(p, id=prefix + "/" + p["id"])
        for prefix, rows in [("dev", read(root / "dev/prompts.jsonl")), ("field", field.prompts())]
        for p in rows
    ]
    dump_rows(root / "prompts.jsonl", more)
    for arm in ARMS:
        rows = old.copy()
        for i, layout in enumerate(TRAIN):
            for j, pair in enumerate(TRAIN_WORDS if i % 2 else ALTERNATE):
                for s, q in enumerate(pair):
                    rows.append(
                        {
                            "messages": [
                                {"role": "user", "content": layout.prompt(q, False)},
                                {"role": "assistant", "content": query(layout, TRAIN_RULES[j][s], arm)},
                            ]
                        }
                    )
        random.Random(72617).shuffle(rows)
        dump_rows(root / (arm + ".jsonl"), rows)


def encode(root, arms):
    from transformers import AutoTokenizer  # noqa: PLC0415

    from ....muse.predict import MODEL, REVISION, TEMPLATE  # noqa: PLC0415
    from ....muse.prepare import DEFAULT  # noqa: PLC0415

    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    tok.chat_template = TEMPLATE.read_text()
    stats = {}
    for arm in arms:
        rows = read(root / (arm + ".jsonl"))
        lengths = []
        for row in rows:
            row["messages"].insert(0, DEFAULT)
            lengths.append(
                len(tok.encode(tok.apply_chat_template(row["messages"], tokenize=False), add_special_tokens=False))
            )
        dest = root / arm / "vanilla.jsonl"
        dest.parent.mkdir()
        dump_rows(dest, rows)
        stats[arm] = {
            "tokens": sum(lengths),
            "longest": max(lengths),
            "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
        }
    if max(s["longest"] for s in stats.values()) > 1024:
        raise ValueError(stats)
    return stats


def prepare(root):
    build(root)
    stats = encode(root, ARMS)
    if (
        max(s["longest"] for s in stats.values()) > 1024
        or abs(stats["contract"]["tokens"] / stats["neutral"]["tokens"] - 1) > 0.02
    ):
        raise ValueError(stats)
    return stats


if __name__ == "__main__":
    sys.stdout.write(json.dumps(prepare(Path(sys.argv[1])), indent=2) + "\n")
