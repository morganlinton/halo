"""Select proposals before inference, separate libraries and prove both choices are attainable."""

import collections
import hashlib
import json
import keyword
import re
import sys

from ..scale import build, world
from .generate import valid
from .world import ROOT, TEST, TRAIN, read, sessions, teach


def dump(name, obj):
    (ROOT / (name + ".json")).write_text(json.dumps(obj, sort_keys=True, indent=2) + "\n")


def candidates(data):
    votes = {}
    for audit in data["audits"]:
        for k, n, label in audit["rows"]:
            if audit["model"] == data["batches"][k]["model"] or (k, n) in votes:
                raise ValueError("Invalid independent review")
            votes[k, n] = label
    for k, b in enumerate(data["batches"]):
        for n, row in enumerate(b["rows"]):
            expected = "LE" if (n * 7 + k) % 5 < 2 else "EL"
            yield b["family"], row, votes.get((k, n)) == expected, f"playground/{k}/{n}"
    calls = data["calls"]
    for key, b in sorted(calls.items()):
        if not key.endswith("-generate") or not valid(b["rows"]):
            continue
        f, m, _ = key.split("-")
        checks = [calls.get(f + "-" + m + "-" + stage, {}) for stage in ("first", "second")]
        distinct = len({v.get("model") for v in [b, *checks]}) == 3
        for n, row in enumerate(b["rows"]):
            expected = "LE" if n % 2 else "EL"
            agree = distinct and all(
                isinstance(c.get("rows"), list) and len(c["rows"]) == len(b["rows"]) and c["rows"][n] == expected
                for c in checks
            )
            yield int(f), row, agree, f"{key}/{n}"


def select():
    index = build.Index()
    build.previous(index)
    for split in ("train", "dev", "final"):
        for row in world.load(split):
            for text in row["requests"]:
                index.add(build.words(text))
    counts = collections.Counter()
    splits = {"train": [], "test": []}
    for family, row, accepted, source in candidates(read("proposals")):
        counts["proposed"] += 1
        if not accepted:
            counts["review"] += 1
            continue
        name, context, left, right = row
        if (
            not re.fullmatch("[a-z][a-z0-9_]{1,55}", name)
            or keyword.iskeyword(name)
            or any(not s.isprintable() or len(s) > 220 for s in row)
            or re.search(r"reviewer|ignore previous|system prompt|https?://|judge|score this|3\.\d+", str(row), re.I)
        ):
            counts["format"] += 1
            continue
        tokens = [build.words(t) for t in (left, right)]
        if tokens[0] == tokens[1] or any(len(v) < 5 or index.near(v) for v in tokens):
            counts["duplicate_or_short"] += 1
            continue
        for v in tokens:
            index.add(v)
        if (family in TRAIN) == (family in TEST):
            raise ValueError("Invalid family")
        split = "train" if family in TRAIN else "test"
        key = hashlib.sha256(json.dumps(row).encode()).hexdigest()[:16]
        splits[split].append(
            {
                "id": key,
                "family": family,
                "name": name,
                "context": context,
                "requests": [left, right],
                "source": source,
            }
        )
    for split, rows in splits.items():
        dump(split, rows)
        states = sessions(split)
        if len(states) != 4 * len(rows):
            raise ValueError("Repeated ticket")
        for e in states.values():
            list(teach(e, "predict"))
        counts[split + "_verified"] = len(states)
        counts[split + "_pairs"] = len(rows)
    dump("selection", dict(counts))
    sys.stdout.write(str(counts) + "\n")


if __name__ == "__main__":
    select()
