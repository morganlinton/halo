"""Freeze goal-independent training and a new workflow quiz."""

import hashlib
import json
import random
import sys
from pathlib import Path

from ..blind import key, prompt
from ..build import INSTRUCTIONS, RULE, SYSTEM, answer, encode, generate, practice

HERE = Path(__file__).parent
SYSTEM_TURN = {
    "role": "system",
    "content": SYSTEM + " " + RULE + " " + INSTRUCTIONS["event"] + " Reply with one letter.",
}


def domains():
    return [line.split("|") for line in (HERE / "workflows.txt").read_text().splitlines()]


def rows():
    items = domains()
    both = {d[0]: d[5] for d in items}
    compact = [(*d[:5], d[6]) for d in items]
    for r in generate("independent", compact, random.Random(74112)):
        if r["code"] == 3:
            r["field"] = both[r["domain"]]
        yield r


def user(r):
    return {
        "role": "user",
        "content": prompt({"domain": r["domain"], "goals": r["goals"], "field": r["field"]}, False),
    }


def example(r):
    return [user(r), {"role": "assistant", "content": answer(r, "event")}]


def reverse(r):
    return {**r, "goals": r["goals"][::-1], "code": {0: 0, 1: 2, 2: 1, 3: 3}[r["code"]]}


def prepare(root):
    root.mkdir(parents=True, exist_ok=False)
    train, demos = practice()
    for arm in ("hidden", "reversed"):
        chats = []
        for r in train:
            # The old two target variants collapse to duplicate prompts when the target disappears.
            item = reverse(r) if arm == "reversed" and r["id"].split("/")[3] == "2" else r
            chats.append({"messages": [SYSTEM_TURN, *example(item)]})
        (root / f"{arm}.jsonl").write_bytes(encode(chats))
    prefix = [SYSTEM_TURN, *sum((example(r) for r in demos), [])]
    prompts = {}
    for r in rows():
        k = key(r, False)
        entry = {"id": k, "messages": prefix + [user(r)]}
        if prompts.setdefault(k, entry) != entry:
            raise ValueError(k)
    (root / "probe.jsonl").write_bytes(encode(prompts.values()))
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.iterdir())}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(prepare(Path(sys.argv[1])), indent=2) + "\n")
