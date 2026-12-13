"""Break semantic pairing while preserving positions, repository, schema and supervised answers."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from ...questions import messages
from ..grade import rows
from ..rehearse import digest
from ..workflows import HERE, TOPICS


def shuffle(tasks, conversations):
    lookup = {messages(t)[0]["content"]: t for t in tasks}
    groups = defaultdict(dict)
    for i, chat in enumerate(conversations):
        turns = chat["messages"]
        if [m["role"] for m in turns] != ["system", "user", "assistant"] * 2:
            raise ValueError("Unexpected conversation format")
        left, right = (lookup[turns[n]["content"]] for n in (1, 4))
        if left["pair"] != right["pair"] or left["id"] == right["id"]:
            raise ValueError("Expected original twins")
        group = groups[left["group"]]
        if left["topic"] in group:
            raise ValueError("Repeated topic")
        group[left["topic"]] = i
    output = [None] * len(conversations)
    for group in groups.values():
        if set(group) != set(TOPICS):
            raise ValueError("Incomplete topic group")
        for n, topic in enumerate(TOPICS):
            i, j = group[topic], group[TOPICS[(n + 1) % len(TOPICS)]]
            output[i] = {"messages": conversations[i]["messages"][:3] + conversations[j]["messages"][3:]}
    return output


def build(root, tokenizer, output):
    from transformers import AutoTokenizer  # noqa: PLC0415

    from ...muse.predict import TEMPLATE  # noqa: PLC0415

    original = root / "inputs/paired.jsonl"
    expected = dict(line.split()[::-1] for line in (HERE / "inputs.sha256").read_text().splitlines())
    if digest(original) != expected[original.name]:
        raise ValueError("Wrong source conversations")
    chats = rows(original)
    control = shuffle(rows(root / "train/train.jsonl"), chats)
    codec = AutoTokenizer.from_pretrained(tokenizer, local_files_only=True)
    codec.chat_template = TEMPLATE.read_text()

    def tokens(data):
        return [
            codec.encode(codec.apply_chat_template(c["messages"], tokenize=False), add_special_tokens=False)
            for c in data
        ]

    before, after = tokens(chats), tokens(control)
    if Counter(t for row in before for t in row) != Counter(t for row in after for t in row):
        raise ValueError("Token inventories differ")
    if max(map(len, after)) > 1024:
        raise ValueError("Control would truncate")
    output.mkdir(parents=True)
    path = output / "paired.jsonl"
    with path.open("x") as stream:
        for chat in control:
            stream.write(json.dumps(chat) + "\n")
    return {
        "rows": len(after),
        "tokens": sum(map(len, after)),
        "longest": max(map(len, after)),
        "sha256": digest(path),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("prepared", "tokenizer", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(build(args.prepared, args.tokenizer, args.output), indent=2) + "\n")
