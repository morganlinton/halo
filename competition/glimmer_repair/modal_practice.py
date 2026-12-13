"""Check the proposed same-style practice pairs on one ephemeral Modal CPU worker."""

import json
import random
import sys
import tempfile
from collections import Counter
from pathlib import Path

import modal

from competition.glimmer_repair.evaluate import reference
from competition.glimmer_repair.spending import store_case
from competition.glimmer_repair.spending_v2.data import SCHEMAS, SPLITS, WORDING, varied_sql

app = modal.App("glimmer-repair-practice-check")
image = modal.Image.debian_slim(python_version="3.12")
if modal.is_local():
    for source in ("evaluate.py", "generate.py", "questions.py", "spending.py", "spending_v2/data.py"):
        image = image.add_local_file(
            Path(__file__).parent / source,
            "/root/competition/glimmer_repair/" + source,
        )


@app.function(
    image=image, serialized=True, include_source=False, cpu=1, memory=512, timeout=120, retries=0, max_containers=1
)
def check():
    count, _, layouts, _ = SPLITS["train"]
    cells = len(layouts) * len(WORDING["train"])
    covered = Counter()
    comparisons = 0
    rng = random.Random("glimmer-spending-v2/73/train")
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch)
        for i in range(count):
            pair = store_case(
                root, "train", i, rng, splits=SPLITS, wording_sets=WORDING, layout_specs=SCHEMAS, tag="v2-"
            )
            style = (i % cells + i // cells) % 4
            for side, task in enumerate(pair):
                covered[task["schema_family"], task["template_family"], side, style] += 1
                sql = varied_sql(task, style, bool(side))
                for fixture in task["fixtures"]:
                    db = root / fixture
                    if reference(db, sql) != reference(db, task["sql"]):
                        raise ValueError(f"{task['id']} disagrees with the reference on {fixture}")
                    comparisons += 1
    if len(covered) != cells * 2 * 4 or set(covered.values()) != {1}:
        raise ValueError("The training examples do not cover all four styles equally")
    return {"practice_pairs": count, "sql_styles_per_meaning": 4, "fixture_comparisons_passed": comparisons}


@app.local_entrypoint()
def main():
    sys.stdout.write(json.dumps(check.remote(), indent=2) + "\n")
