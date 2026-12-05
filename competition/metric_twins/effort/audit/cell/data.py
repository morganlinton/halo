"""Build SQL-only targets with or without a minimal diagnostic example."""

import hashlib
import json
import random
import sys
from pathlib import Path

from ....generate import dump_rows
from ... import workflows
from ..witness import prospect
from ..witness.scope_score import read
from .design import TEST, TOPICS, TRAIN, check, choices, prompt, queries, records

ARMS = ("plain", "agree", "expose")


def build(root):
    root.mkdir(parents=True)
    rng = random.Random("one-cell-v1")
    if (
        workflows.generate(root / "original", "train")
        != json.loads((workflows.HERE / "seal.json").read_text())["train"]
    ):
        raise ValueError("Source training data changed")
    original = read(root / "original/vanilla.jsonl")
    common = rng.sample(original, 96)
    arms = {name: common.copy() for name in ARMS}
    examples = []
    for domain in TRAIN:
        for t, topic in enumerate(TOPICS):
            for side in (0, 1):
                agree, expose, value = rng.choice(choices(t, side))
                for rows in (agree, expose):
                    check(domain, rows)
                text = prompt(domain, t, side)
                sql = queries(domain)[t][side]
                examples.append(
                    {
                        "question": text,
                        "sql": sql,
                        "topic": topic,
                        "side": side,
                        "agree": records(agree),
                        "expose": records(expose),
                        "expected": value,
                    }
                )
                for name in ARMS:
                    hint = ""
                    if name != "plain":
                        rows = examples[-1][name]
                        hint = f"\nExample rows in column order: {json.dumps(rows)}. The correct count here is {value}. Write SQL for any data."
                    arms[name].append(
                        {"messages": [{"role": "user", "content": text + hint}, {"role": "assistant", "content": sql}]}
                    )
    order = list(range(192))
    rng.shuffle(order)
    for name, rows in arms.items():
        dump_rows(root / (name + ".jsonl"), [rows[i] for i in order])
    dump_rows(root / "examples.jsonl", examples)
    dump_rows(root / "prompts.jsonl", prompts())


def prompts():
    result = []
    for i, domain in enumerate(TEST):
        joined = i % 2 == 1
        for t, topic in enumerate(TOPICS):
            for side in (0, 1):
                result.append(
                    {
                        "id": f"{i}/{topic}/{side}",
                        "messages": [{"role": "user", "content": prompt(domain, t, side, True, joined)}],
                    }
                )
        for t, pair in enumerate(composed(domain)):
            for side, q in enumerate(pair):
                intro = prompt(domain, 0, 0, True, joined).rsplit("\n", 1)[0]
                result.append(
                    {"id": f"{i}/compose{t}/{side}", "messages": [{"role": "user", "content": intro + "\n" + q}]}
                )
    return result + [dict(p, id="regression/" + p["id"]) for p in prospect.prompts()]


def composed(domain):
    _, g, _, a, b = domain
    return [
        (
            f"How many {g} histories had {a} and {b} together on the opening event?",
            f"How many {g} histories had {a} and {b} together on the closing event?",
        ),
        (
            f"Count events marked {a} in histories where {b} never occurs.",
            f"Count events marked {a} where that event itself lacks {b}, whatever happens elsewhere.",
        ),
        (
            f"How many {g} histories show {a} on every event and {b} on at least one?",
            f"How many {g} histories show {a} on at least one event and {b} on every event?",
        ),
    ]


def prepare(root):
    from transformers import AutoTokenizer  # noqa: PLC0415

    from ....muse.predict import MODEL, REVISION, TEMPLATE  # noqa: PLC0415
    from ....muse.prepare import DEFAULT  # noqa: PLC0415

    build(root)
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    tok.chat_template = TEMPLATE.read_text()
    stats = {}
    for arm in ARMS:
        out = root / arm
        out.mkdir()
        rows = read(root / (arm + ".jsonl"))
        lengths = []
        for row in rows:
            row["messages"].insert(0, DEFAULT)
            lengths.append(
                len(tok.encode(tok.apply_chat_template(row["messages"], tokenize=False), add_special_tokens=False))
            )
        dest = out / "vanilla.jsonl"
        dump_rows(dest, rows)
        stats[arm] = {
            "tokens": sum(lengths),
            "longest": max(lengths),
            "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
        }
    if max(v["longest"] for v in stats.values()) > 1024 or stats["agree"]["tokens"] != stats["expose"]["tokens"]:
        raise ValueError(stats)
    return stats


if __name__ == "__main__":
    sys.stdout.write(json.dumps(prepare(Path(sys.argv[1])), indent=2) + "\n")
