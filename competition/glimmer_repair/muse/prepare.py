"""Format the frozen spending corpus for Glimmer and verify the token budgets."""

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

from ..questions import messages

# Same text Glimmer's official template supplies when the conversation has no system turn.
DEFAULT = {"role": "system", "content": "You are a helpful AI assistant.\nKnowledge cutoff: 2026-01-04."}


def render_training(training, out, snapshot, expected):
    from transformers import AutoTokenizer  # noqa: PLC0415

    from .predict import MODEL, REVISION, TEMPLATE  # noqa: PLC0415

    out.mkdir(exist_ok=True, parents=True)
    tokenizer = AutoTokenizer.from_pretrained(snapshot or MODEL, revision=REVISION)
    tokenizer.chat_template = TEMPLATE.read_text()
    span_header = "<|start|>assistant to=user<|message|>"
    stats, targets = {}, {}
    for arm in ("vanilla", "paired"):
        source = training / (arm + ".jsonl")
        assert hashlib.sha256(source.read_bytes()).hexdigest() == expected[arm]
        lengths, answers = [], Counter()
        with (out / source.name).open("w") as dest:
            for line in source.read_text().splitlines():
                turns = json.loads(line)["messages"]
                chat = []
                for user, answer in zip(turns[::2], turns[1::2], strict=True):
                    chat.extend([DEFAULT, user, answer])
                    text = tokenizer.apply_chat_template([user, answer], tokenize=False)
                    single = tokenizer.apply_chat_template([DEFAULT, user, answer], tokenize=False)
                    assert text == single
                    prefix = tokenizer.apply_chat_template([user], tokenize=False, add_generation_prompt=True)
                    assert text == prefix + " to=user<|message|>" + answer["content"] + "<|eot|>"
                    answers[answer["content"]] += 1
                rendered = tokenizer.apply_chat_template(chat, tokenize=False)
                assert rendered.count(span_header) == len(turns) // 2
                lengths.append(len(tokenizer.encode(rendered, add_special_tokens=False)))
                print(json.dumps({"messages": chat}), file=dest)
        targets[arm] = answers
        stats[arm] = {"rows": len(lengths), "tokens": sum(lengths), "longest": max(lengths)}
    assert targets["vanilla"] == targets["paired"]
    assert max(v["longest"] for v in stats.values()) <= 1024
    assert abs(stats["paired"]["tokens"] / stats["vanilla"]["tokens"] - 1) < 0.02
    return stats


def prepare(corpus, out, snapshot, *, training=None, expected=None):
    training = training or corpus
    expected = expected or json.loads((Path(__file__).parents[1] / "spending_v1/fingerprints.json").read_text())
    stats = render_training(training, out, snapshot, expected)
    for split, limit, name in (("dev", 2, "dev"), ("test", 48, "quiz")):
        rows = [json.loads(line) for line in (corpus / (split + ".jsonl")).read_text().splitlines()][:limit]
        assert len(rows) == limit
        with (out / (name + ".jsonl")).open("w") as dest:
            for row in rows:
                print(json.dumps({"id": row["id"], "messages": messages(row)}), file=dest)
    sys.stdout.write(json.dumps(stats, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--snapshot")
    args = parser.parse_args()
    prepare(args.corpus, args.out, args.snapshot)
