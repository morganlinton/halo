"""Use exactly the old shuffle, original lessons, metadata, prompt and number of updates."""

import json
import random
import sys
from pathlib import Path

from .....generate import dump_rows
from ...contracts import data
from ...retry_lab.data import arc_rows
from ...witness.scope_score import read
from ..design import MODES, TRAIN, prompt, target
from .design import LAYOUT, QUIZ, lessons

ARMS = ("variety",)


def prompts():
    return [
        {
            "id": f"fresh/0/{m}/{j}/{w}",
            "messages": [{"role": "user", "content": prompt(LAYOUT, mode, row[w], "projection", w)}],
        }
        for m, mode in enumerate(MODES)
        for j, row in enumerate(QUIZ)
        for w in (0, 1)
    ]


def build(root, arc):
    data.build(root / "prior")
    rows = read(root / "prior/train/vanilla.jsonl")
    dev = [r for r in read(root / "prior/prompts.jsonl") if r["id"].startswith("dev/")]
    for i, schema in enumerate(TRAIN):
        for mode in MODES:
            for q, expr, _ in lessons(i):
                rows.append(
                    {
                        "messages": [
                            {"role": "user", "content": prompt(schema, mode, q, "projection")},
                            {"role": "assistant", "content": target(schema, mode, expr, "projection")},
                        ]
                    }
                )
    if len(rows) != 384:
        raise ValueError("Unexpected training length")
    random.Random(71944).shuffle(rows)
    dump_rows(root / "variety.jsonl", rows)
    dump_rows(root / "prompts.jsonl", prompts() + dev + arc)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    build(root, arc_rows(Path("/input/arc.jsonl")))
    sys.stdout.write(json.dumps(data.encode(root, ARMS), indent=2) + "\n")
