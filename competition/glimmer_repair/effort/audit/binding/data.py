"""Vary only SQL targets on the same shuffled aggregation training rows."""

import json
import random
import re
import sys
from pathlib import Path

from ....generate import dump_rows
from ..contracts import data, design
from ..retry_lab.data import arc_rows
from ..witness.scope_score import read
from .design import prompts

ARMS = ("varied", "bound")


def replace_names(sql, w, n):
    return re.sub(r"\b[wn]\b", lambda m: w if m[0] == "w" else n, sql)


def target(layout, rule, arm, pair):
    if arm == "varied":
        return replace_names(design.query(layout, rule, "direct"), *pair)
    src = layout.source()[1:-1].replace(" AS w", "").replace(" AS n", "")
    expr = replace_names(rule[1], "facts.hits", "facts.tries")
    return f"WITH facts(agent,hits,tries) AS ({src}) SELECT facts.agent,{expr} FROM facts GROUP BY facts.agent"


def build(root, arc):
    data.build(root / "prior")
    rng = random.Random(58437)
    replacements = {}
    for layout in design.TRAIN:
        for rules in design.TRAIN_RULES:
            for rule in rules:
                sql = design.query(layout, rule, "direct")
                names = rng.sample(list("abcdefghijklmnpqrstuvwxyz"), 2)
                replacements[sql] = {arm: target(layout, rule, arm, names) for arm in ARMS}
    for arm in ARMS:
        rows = read(root / "prior/direct.jsonl")
        changed = 0
        for row in rows:
            last = row["messages"][-1]
            if last["content"] in replacements:
                last["content"] = replacements[last["content"]][arm]
                changed += 1
        if changed != 192:
            raise ValueError(changed)
        dump_rows(root / (arm + ".jsonl"), rows)
    old = [r for r in read(root / "prior/prompts.jsonl") if not r["id"].startswith("new/")]
    dump_rows(root / "prompts.jsonl", prompts() + old + arc)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    build(root, arc_rows(Path("/input/arc.jsonl")))
    sys.stdout.write(json.dumps(data.encode(root, ARMS), indent=2) + "\n")
