"""Hold every action fixed. Supervise comparison bits in one arm only."""

import argparse
import hashlib
import json
import random
from pathlib import Path

from ...probe import write
from .world import TOOLS, sessions

ARMS = ("direct", "compare")
SEEDS = (41, 73, 107)


def teacher(s, compare):
    while not s.done:
        last = s.history[-1][0].split()[1] if s.history else None
        label = "--"
        if last == "CHECK":
            action = "DONE"
        elif last == "PROBE":
            bits = s.bits()
            if compare:
                label = bits
            action = "EDIT " + TOOLS[bits.index("1")] + " " + s.ticket.expression() if "1" in bits else "CHECK"
        else:
            action = "PROBE"
        raw = label + " " + action
        yield {"messages": s.messages() + [{"role": "assistant", "content": raw}]}
        s.step(raw)
    if not s.checked or not s.solved():
        raise ValueError("Teacher failed")


def lessons(arm):
    if arm not in ARMS:
        raise ValueError(arm)
    rows = [r for s in sessions("train").values() for r in teacher(s, arm == "compare")]
    random.Random(41).shuffle(rows)
    return rows


def prepare(root):
    for arm in ARMS:
        folder = root / arm
        folder.mkdir(parents=True, exist_ok=False)
        write(folder / "vanilla.jsonl", lessons(arm))


def measure(root, out):
    from transformers import AutoTokenizer  # noqa: PLC0415

    from ....muse.predict import MODEL, REVISION, TEMPLATE  # noqa: PLC0415

    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    tok.chat_template = TEMPLATE.read_text()
    info = {}
    for arm in ARMS:
        path = root / arm / "vanilla.jsonl"
        sizes = []
        for line in path.read_text().splitlines():
            turns = json.loads(line)["messages"]
            text = tok.apply_chat_template(turns, tokenize=False)
            marker = "<|start|>assistant to=user<|message|>"
            if text.count(marker) != 1 or marker + turns[-1]["content"] not in text:
                raise ValueError("Unexpected target")
            sizes.append(len(tok.encode(text, add_special_tokens=False)))
        if len(sizes) != 360 or max(sizes) > 1024:
            raise ValueError("Practice count or length changed")
        info[arm] = {
            "rows": len(sizes),
            "tokens": sum(sizes),
            "longest": max(sizes),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    if abs(info["direct"]["tokens"] / info["compare"]["tokens"] - 1) > 0.05:
        raise ValueError("Token budgets differ by over five percent")
    out.write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--measure", type=Path)
    args = parser.parse_args()
    prepare(args.root)
    if args.measure:
        measure(args.root, args.measure)
