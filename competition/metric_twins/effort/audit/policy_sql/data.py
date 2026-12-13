"""Train the same policy examples in two SQL interfaces. Preserve original development prompts."""

import json
import random
import sys
from pathlib import Path

from ....generate import dump_rows
from ..contracts import data
from ..retry_lab.data import arc_rows
from ..witness.scope_score import read
from .design import ARMS, LESSONS, MODES, TRAIN, prompt, prompts, target


def build(root, arc):
    data.build(root / "prior")
    original = read(root / "prior/train/vanilla.jsonl")
    dev = [p for p in read(root / "prior/prompts.jsonl") if p["id"].startswith("dev/")]
    for arm in ARMS:
        rows = original.copy()
        for schema in TRAIN:
            for mode in MODES:
                for q, expr in LESSONS:
                    rows.append(
                        {
                            "messages": [
                                {"role": "user", "content": prompt(schema, mode, q, arm)},
                                {"role": "assistant", "content": target(schema, mode, expr, arm)},
                            ]
                        }
                    )
        random.Random(71944).shuffle(rows)
        dump_rows(root / (arm + ".jsonl"), rows)
        dump_rows(root / (arm + "-prompts.jsonl"), prompts(arm) + dev + arc)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    build(root, arc_rows(Path("/input/arc.jsonl")))
    sys.stdout.write(json.dumps(data.encode(root, ARMS), indent=2) + "\n")
