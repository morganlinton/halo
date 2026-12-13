"""Select paired teacher proposals without using model scores. Keep whole operation families apart."""

import argparse
import hashlib
import io
import json
import keyword
import random
import re
import subprocess
import sys
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

from .world import ROOT, rules

MARKS = "!#$%&()*+,-./:;<=>?@[]^_`{|}\\'\""
MARKS += "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
EXPECTED = (
    "AB AB",
    "AB A",
    "A AB",
    "ABCD ABCD",
    "A A",
    "AB AC",
    "ABCD ABCD",
    "ACD ACD",
    "ACD ACD",
    "AC AC",
    "ACD ACD",
    "ACD ACD",
)
SPLIT = ("train", "train", "train", "train", "train", "dev", "train", "final", "final", "final", "final", "final")
PLACE = re.compile(r"\{([ABCD])\}")


def words(text, tools=()):
    text = PLACE.sub(" symbol ", text)
    for tool in tools:
        text = text.replace(tool, " tool ")
    return re.findall("[a-z]+", text.lower())


def shingles(tokens):
    return set(zip(tokens, tokens[1:], tokens[2:], tokens[3:], strict=False))


class Index:
    def __init__(self):
        self.sizes = []
        self.ids = defaultdict(list)
        self.exact = set()

    def add(self, tokens):
        parts = shingles(tokens)
        self.exact.add(tuple(tokens))
        for part in parts:
            self.ids[part].append(len(self.sizes))
        self.sizes.append(len(parts))

    def near(self, tokens):
        if tuple(tokens) in self.exact:
            return True
        parts = shingles(tokens)
        counts = Counter(i for part in parts for i in self.ids.get(part, ()))
        return any(n / (len(parts) + self.sizes[i] - n) >= 0.72 for i, n in counts.items())


def strings(x):
    if isinstance(x, str):
        if 24 <= len(x) <= 600:
            yield x
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)
    elif isinstance(x, dict):
        yield from strings(list(x.values()))


def previous(index):
    # Pin the same historical tree independently of the current package path.
    data = subprocess.check_output(["git", "archive", "aed0d5bba856372bba0cf08511cbde0fc8844609"])
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        for member in archive:
            if not member.isfile() or not member.name.endswith((".json", ".jsonl")):
                continue
            raw = archive.extractfile(member).read()
            rows = [json.loads(raw)] if member.name.endswith(".json") else map(json.loads, raw.splitlines())
            for row in rows:
                for text in strings(row):
                    if text not in seen and len(words(text)) >= 7:
                        index.add(words(text))
                        seen.add(text)
    return len(seen)


def render(text, letters):
    text = re.sub(r"""(['"`])(\{[ABCD]\})\1""", r"\2", text)
    return PLACE.sub(lambda m: repr(letters["ABCD".index(m[1])]), text)


def build(source):
    batches = source["batches"]
    checks = {}
    for batch in source["checks"]:
        for key, label in zip(batch["ids"], batch["labels"], strict=True):
            if key in checks:
                raise ValueError("Duplicate judgment")
            checks[key] = label

    rng = random.Random(673)
    index = Index()
    old = previous(index)
    counts = Counter()
    tool_pairs = set()
    programs = set()
    splits = defaultdict(list)
    candidates = [(i, j, row) for i, b in enumerate(batches) for j, row in enumerate(b["rows"])]
    rng.shuffle(candidates)
    for i, j, row in candidates:
        b = batches[i]
        family = b["family"]
        if checks[f"{i}-{j}"] != family:
            counts["independent_disagreement"] += 1
            continue
        if len(row) != 4 or not all(isinstance(x, str) for x in row):
            counts["shape"] += 1
            continue
        tools = row[:2]
        prompts = row[2:]
        if len(set(tools)) != 2 or not all(
            re.fullmatch("[a-z][a-z0-9_]{1,35}", t) and not keyword.iskeyword(t) for t in tools
        ):
            counts["identifier"] += 1
            continue
        if tuple(sorted(tools)) in tool_pairs:
            counts["tool_pair"] += 1
            continue
        if any(
            not set(expected) <= set(PLACE.findall(t))
            for t, expected in zip(prompts, EXPECTED[family].split(), strict=True)
        ):
            counts["slots"] += 1
            continue
        if any(
            not t.isprintable()
            or len(t) > 265
            or re.search(r"ignore previous|reviewer|system prompt|https?://|judge|score this", t, re.I)
            for t in prompts
        ):
            counts["prose"] += 1
            continue
        tokens = [words(t, tools) for t in prompts]
        if any(index.near(v) or index.near(words(t)) for v, t in zip(tokens, prompts, strict=True)):
            counts["near_duplicate"] += 1
            continue
        for _ in range(500):
            letters = "".join(rng.sample(MARKS, 4))
            ops = [repr(v) for v in rules(family, letters)]
            if not programs.intersection(ops):
                break
        else:
            counts["operation_collision"] += 1
            continue
        programs.update(ops)
        tool_pairs.add(tuple(sorted(tools)))
        for v, t in zip(tokens, prompts, strict=True):
            index.add(v)
            index.add(words(t))
        split = SPLIT[family]
        key = hashlib.sha256(json.dumps(row).encode()).hexdigest()[:14]
        splits[split].append(
            {
                "id": key,
                "family": family,
                "source": [i, j],
                "model": b["model"],
                "letters": letters,
                "depth": len(splits[split]) % 4,
                "tools": tools,
                "requests": [render(t, letters) for t in prompts],
            }
        )
    return splits, {
        "prior_strings": old,
        "proposed_pairs": len(candidates),
        "rejected": dict(counts),
        "accepted_pairs": {k: len(v) for k, v in splits.items()},
    }


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path, default=ROOT, nargs="?")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    splits, stats = build(json.loads(args.source.read_text()))
    for split, rows in splits.items():
        save(args.out / (split + ".json"), rows)
    save(args.out / "selection.json", stats)
    sys.stdout.write(json.dumps(stats) + "\n")
