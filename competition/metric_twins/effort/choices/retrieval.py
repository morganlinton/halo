"""Training-only text retrieval baseline for the calculator. No model weights."""

import argparse
import json
import math
import re
import sys
from collections import Counter

from .build import generate
from .score import grade
from .tools import execute, messages, target


def tokens(text):
    # Strip the shared menu, numeric values and option names. Keep the question and evidence descriptions.
    return Counter(re.findall(r"[a-z]{2,}", text.lower()))


def fit(rows):
    docs = [tokens(x["body"].split("\n", 1)[1]) for x in rows]
    df = Counter(word for doc in docs for word in doc)

    def vector(doc):
        weights = {w: n * (1 + math.log((1 + len(docs)) / (1 + df[w]))) for w, n in doc.items() if w in df}
        norm = math.sqrt(sum(v * v for v in weights.values())) or 1
        return {w: v / norm for w, v in weights.items()}

    vectors = [vector(doc) for doc in docs]

    def predict(text):
        q = vector(tokens(text))

        def similarity(i):
            return sum(v * q.get(w, 0) for w, v in vectors[i].items())

        return target(rows[max(range(len(rows)), key=similarity)])

    return predict


def evaluate():
    sets = dict(generate())
    result = {}
    for arm in ("ordinary", "contrast"):
        predict = fit(sets[arm])
        for alt in (False, True):
            outputs = []
            for row in sets["dev"]:
                text = messages(row, alt)[-1]["content"]
                action = predict("\n".join(text.splitlines()[-5:]))
                value = execute(action, row["body"].splitlines()[-4:-1])
                outputs.append({"id": row["id"], "output": value if action == target(row) else ""})
            result[arm + ("-alt" if alt else "-menu")] = grade(sets["dev"], outputs)
    return result


if __name__ == "__main__":
    argparse.ArgumentParser().parse_args()
    sys.stdout.write(json.dumps(evaluate(), indent=2) + "\n")
