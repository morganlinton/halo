"""Select eight distinct request pairs per operation before any model sees them."""

import hashlib
import json
import keyword
import random
import re
from collections import Counter

from ..scale.build import Index, previous, words
from ..scale.world import load
from ..sources.generate import valid
from ..sources.world import read
from .world import ROOT, sessions, teach


def select():
    index = Index()
    previous(index)
    for rows in [load("train"), load("dev"), load("final"), read("train"), read("test")]:
        for r in rows:
            for t in r["requests"]:
                index.add(words(t))
    rng = random.Random(712)
    quota = Counter()
    selected = []
    literals = set()
    candidates = []
    for batch in json.loads((ROOT / "proposals.json").read_text()):
        f = batch["family"]
        rows = batch["rows"]
        labels = batch.get("audit", {}).get("rows", [])
        if not valid(rows) or not isinstance(labels, list) or len(labels) != len(rows):
            continue
        for n, row in enumerate(rows):
            candidates.append((f, n, row, labels[n]))
    rng.shuffle(candidates)
    for f, n, row, label in candidates:
        a, b, left, right = row
        if quota[f] >= 8 or label != ("LR" if n % 2 else "RL"):
            continue
        if a == b or any(not re.fullmatch("[a-z][a-z_0-9]{1,47}", name) or keyword.iskeyword(name) for name in (a, b)):
            continue
        if any(
            "{A}" not in text or "{B}" not in text or not text.isprintable() or len(text) > 245
            for text in (left, right)
        ):
            continue
        tokens = [words(t) for t in (left, right)]
        if tokens[0] == tokens[1] or any(index.near(v) for v in tokens):
            continue
        for v in tokens:
            index.add(v)
        while True:
            letters = "".join(rng.sample("ABCDXYZ0123456789?+!@#%:;_-", 2))
            if letters not in literals:
                break
        literals.add(letters)
        selected.append(
            {
                "id": hashlib.sha256(json.dumps(row).encode()).hexdigest()[:14],
                "family": f,
                "tools": [a, b],
                "letters": letters,
                "depth": quota[f] % 4,
                "requests": [t.replace("{A}", letters[0]).replace("{B}", letters[1]) for t in (left, right)],
            }
        )
        quota[f] += 1
    if quota != Counter(dict.fromkeys(range(4), 8)):
        raise ValueError(quota)
    return selected


def verify():
    states = sessions()
    if len(states) != 768:
        raise ValueError("Incomplete quiz")
    for key, e in states.items():
        pair, side, install, mode = key.split("/")
        other = states[f"{pair}/{1 - int(side)}/{install}/{mode}"]
        x = e.ticket.probe()
        if e.ticket.expected(x) == other.ticket.expected(x):
            raise ValueError("Indistinguishable pair")
        list(teach(e))


if __name__ == "__main__":
    (ROOT / "test.json").write_text(json.dumps(select(), sort_keys=True, indent=2) + "\n")
    verify()
