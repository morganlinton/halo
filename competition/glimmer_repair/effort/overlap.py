"""Report aggregate template overlap without creating quiz rows, answers or predictions."""

import json
import re
import sys
from itertools import combinations

from .workflows import SPLITS, WORDS, schema


def tokens(text):
    return tuple(re.findall(r"[a-z0-9]+", text.casefold()))


def inventory(split):
    layouts, repeats, _ = SPLITS[split]
    forms = [WORDS[split][i % len(WORDS[split])] for i in range(repeats)]
    phrases = [(stem, phrase) for stem, topics in forms for pair in topics for phrase in pair]
    return {
        "ddl": {tokens(schema(name)[0]) for name in layouts},
        "stem": {tokens(stem) for stem, _ in forms},
        "metric": {tokens(phrase) for _, phrase in phrases},
        "question": {tokens(stem.format(repo="repository", metric=phrase)) for stem, phrase in phrases},
    }


def similarity(a, b):
    left = set(zip(a, a[1:], strict=False))
    right = set(zip(b, b[1:], strict=False))
    if not left or not right:
        raise ValueError("Need at least two tokens per phrase")
    return len(left & right) / len(left | right)


def compare(left, right):
    result = {}
    for key, a in left.items():
        b = right[key]
        counts = {"unique": [len(a), len(b)], "exact_matches": len(a & b)}
        if key in ("question", "metric"):
            nearest = [max(similarity(x, y) for x in a) for y in b]
            counts.update(max_bigram_jaccard=max(nearest), right_at_least_0_8=sum(v >= 0.8 for v in nearest))
        result[key] = counts
    return result


def audit():
    return {f"{a}_to_{b}": compare(inventory(a), inventory(b)) for a, b in combinations(SPLITS, 2)}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(audit(), indent=2) + "\n")
