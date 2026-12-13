"""Exploratory simple source baselines. Fit text similarity on practice descriptions only."""

import json
import math
import sys
from collections import Counter

from .build import corpus
from .score import score
from .switch import records


def features(text):
    text = " " + text.lower() + " "
    return Counter(text[i : i + n] for n in (3, 4, 5) for i in range(len(text) - n + 1))


def fit():
    train = {(r["goal"], v["field"]): v["valid"] for r in corpus(False) for v in r["feeds"].values()}
    docs = {k: features(" ".join(k)) for k in sorted(train)}
    df = Counter(t for doc in docs.values() for t in doc)

    def vector(doc):
        v = {t: n * (1 + math.log((1 + len(docs)) / (1 + df[t]))) for t, n in doc.items() if t in df}
        norm = math.sqrt(sum(n * n for n in v.values())) or 1
        return {t: n / norm for t, n in v.items()}

    vectors = {k: vector(doc) for k, doc in docs.items()}

    def eligible(goal, field):
        query = vector(features(goal + " " + field))

        def similarity(k):
            return sum(n * vectors[k].get(t, 0) for t, n in query.items())

        return train[max(vectors, key=similarity)]

    return eligible


def baseline(rows):
    eligible = fit()
    all_sources = {x["id"]: " ".join(x["feeds"]) for x in rows}
    nearest = {
        x["id"]: " ".join(k for k, v in x["feeds"].items() if eligible(x["goal"], v["field"])) or "NONE" for x in rows
    }
    return {"all_sources": score("sources", all_sources, rows), "nearest_description": score("sources", nearest, rows)}


if __name__ == "__main__":
    sys.stdout.write(json.dumps({"primary": baseline(corpus(True)), "switch": baseline(records())}, indent=2) + "\n")
