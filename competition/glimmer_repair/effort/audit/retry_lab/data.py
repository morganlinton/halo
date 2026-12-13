"""Mix original workflow practice, aggregation practice and counterfactual replay lessons."""

import hashlib
import json
import random
import sys
from pathlib import Path

from ....generate import dump_rows
from ..contracts import data
from ..witness.scope_score import read
from .design import LESSONS, QUESTIONS, TEST, TRAIN, query

ARMS = ("nested", "staged")


def prompts():
    return [
        {"id": f"retry/{i}/{j // 2}/{j % 2}", "messages": [{"role": "user", "content": layout.prompt(q, True)}]}
        for i, layout in enumerate(TEST)
        for j, (q, _) in enumerate(QUESTIONS)
    ]


def build(root, arc):
    data.build(root / "mix")
    original = read(root / "mix/train/vanilla.jsonl")
    other = [r for r in read(root / "mix/direct.jsonl") if r not in original]
    if len(other) != 192:
        raise ValueError("Unexpected overlap")
    common = original + random.Random(532).sample(other, 96)
    for arm in ARMS:
        rows = common.copy()
        for layout in TRAIN:
            for q, expr in LESSONS:
                rows.append(
                    {
                        "messages": [
                            {"role": "user", "content": layout.prompt(q, False)},
                            {"role": "assistant", "content": query(layout, expr, arm)},
                        ]
                    }
                )
        random.Random(12831).shuffle(rows)
        dump_rows(root / (arm + ".jsonl"), rows)
    previous = [r for r in read(root / "mix/prompts.jsonl") if not r["id"].startswith("field/")]
    dump_rows(root / "prompts.jsonl", prompts() + previous + arc)


def arc_rows(path):
    rows = read(path)
    digest = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    if digest != "88fee503275c304386ddba24c623a698c193a37d71ccc244cf7e194704f9f0f8":
        raise ValueError("Changed ARC prompts")
    return rows


if __name__ == "__main__":
    root = Path(sys.argv[1])
    build(root, arc_rows(Path("/input/arc.jsonl")))
    sys.stdout.write(json.dumps(data.encode(root, ARMS), indent=2) + "\n")
