"""Compare extra negative examples with equally long balanced practice."""

import hashlib
import json
import random
import sys
from pathlib import Path

from ...blind import key
from ...build import TRAIN, encode, practice
from ..build import SYSTEM_TURN, example, reverse, user

HERE = Path(__file__).parent


def lines(name):
    return [s.split("|") for s in (HERE / name).read_text().splitlines()]


def training(arm):
    old, _ = practice()
    items = [reverse(r) if r["id"].split("/")[3] == "2" else r for r in old]
    for (domain, a, b, *_), (name, neutral, *extra) in zip(TRAIN, lines("practice.txt"), strict=True):
        if domain != name or len(extra) != 6:
            raise ValueError(name)
        fields = [neutral, *extra[:3]] if arm == "neither" else [neutral, *extra[3:]]
        for i, field in enumerate(fields):
            r = {"domain": domain, "goals": [a, b], "field": field, "code": 0 if arm == "neither" else i}
            items.extend((r, reverse(r)))
    random.Random(245).shuffle(items)
    return [{"messages": [SYSTEM_TURN, *example(r)]} for r in items]


def rows():
    rng = random.Random(8504)
    for i, (domain, a, b, x, y, z) in enumerate(lines("quiz.txt")):
        roster = rng.sample(range(100, 999), 8)
        # A shared partial record supplies the first three IDs for both goals.
        # The unrelated field sometimes covers the missing ID and sometimes does not.
        noise = (roster, roster[4:], roster[:4])[(i // 4) % 3]
        both = [f"individual results for {x} and {y}", f"{x} plus {y}", f"two booleans, {y} alongside {x}"][i % 3]
        fields = [
            (x, 1, roster[3:-1] if i % 4 in (1, 3) else roster[3:]),
            (y, 2, roster[3:-1] if i % 4 in (0, 3) else roster[3:]),
            (both, 3, roster[:3]),
            (z, 0, noise),
        ]
        rng.shuffle(fields)
        for view in (0, 1):
            for side in (1, 2):
                for j, (field, code, ids) in enumerate(fields):
                    r = {
                        "id": f"quiz/{i}/{view}/{side}/{j}",
                        "domain": domain,
                        "goals": [a, b],
                        "field": field,
                        "code": code,
                        "roster": roster,
                        "ids": ids,
                        "target": side,
                    }
                    yield {**reverse(r), "target": 3 - side} if bool(view) ^ bool(i % 2) else r


def prepare(root):
    root.mkdir(parents=True, exist_ok=False)
    for arm in ("balanced", "neither"):
        (root / f"{arm}.jsonl").write_bytes(encode(training(arm)))
    _, demos = practice()
    prefix = [SYSTEM_TURN, *sum((example(r) for r in demos), [])]
    prompts = {}
    for r in rows():
        k = key(r, False)
        item = {"id": k, "messages": prefix + [user(r)]}
        if prompts.setdefault(k, item) != item:
            raise ValueError(k)
    (root / "probe.jsonl").write_bytes(encode(prompts.values()))
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.iterdir())}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(prepare(Path(sys.argv[1])), indent=2) + "\n")
