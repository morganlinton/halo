"""Check for repeated task bodies across practice and evaluation, excluding shared instructions."""

import json
import re
import sys

from .data import practice, quiz
from .delivery import delivery
from .field import field
from .varied import practice as varied


def grams(text):
    normalized = re.sub(r"\s+", " ", re.sub(r"\d+", "#", text.lower())).strip()
    return {normalized[i : i + 5] for i in range(len(normalized) - 4)}


def check(training, tests):
    scores = []
    train = [(r["id"], grams(r["text"])) for r in training]
    for row in tests:
        b = grams(row["text"])
        for ident, a in train:
            common = len(a & b)
            score = common / (len(a) + len(b) - common)
            scores.append((score, ident, row["id"]))
    top, train_id, test_id = max(scores)
    return {
        "comparisons": len(scores),
        "identical_gram_sets": sum(x[0] == 1 for x in scores),
        "max_jaccard": top,
        "practice_id": train_id,
        "evaluation_id": test_id,
    }


def report():
    panels = {"scope": quiz(), "git": delivery(), "field": field()}
    return {
        arm: {name: check(train, rows) for name, rows in panels.items()}
        for arm, train in [("job_lists", practice()), ("varied", varied())]
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(), indent=2, sort_keys=True) + "\n")
