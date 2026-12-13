"""Match the trajectories. Only the first prediction and its appearance in history differ."""

import json
import random
import sys
from pathlib import Path

from ...probe import write
from ..evidence.run import digest
from ..evidence.world import TOOLS
from .tasks import ARMS, Episode, practice


def teacher(e, predict, direct=False):
    s = e.case
    while not e.done:
        last = s.history[-1][0].split()[1] if s.history else None
        if last == "CHECK":
            raw = "-- DONE"
        elif last == "PROBE":
            bits = s.bits()
            expr = s.helper_expr(s.ticket.direction) if s.ticket.kind == "normalize" else s.ticket.expression()
            raw = bits + " " + (f"EDIT {TOOLS[bits.index('1')]} {expr}" if "1" in bits else "CHECK")
        elif predict and not last:
            raw = repr(s.ticket.expected(s.ticket.probe())) + " PROBE"
        else:
            raw = "-- PROBE"
        if direct:
            raw = "-- " + raw.split(" ", 1)[1]
        yield {"messages": e.messages() + [{"role": "assistant", "content": raw}]}
        e.step(raw)
    if not s.solved() or not s.checked:
        raise ValueError("Incorrect teaching trajectory")


def lessons(arm):
    rows = [r for s in practice().values() for r in teacher(Episode(s), arm == "predict", arm == "direct")]
    random.Random(41).shuffle(rows)
    return rows


def prepare(root, arms=ARMS):
    for arm in arms:
        folder = root / arm
        folder.mkdir(parents=True)
        write(folder / "vanilla.jsonl", lessons(arm))


def measure(root, arms=ARMS):
    from transformers import AutoTokenizer  # noqa: PLC0415

    from ....muse.predict import MODEL, REVISION, TEMPLATE  # noqa: PLC0415

    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    tok.chat_template = TEMPLATE.read_text()
    info = {}
    for arm in arms:
        p = root / arm / "vanilla.jsonl"
        sizes = []
        for line in p.read_text().splitlines():
            turns = json.loads(line)["messages"]
            text = tok.apply_chat_template(turns, tokenize=False)
            marker = "<|start|>assistant to=user<|message|>"
            if text.count(marker) != 1 or marker + turns[-1]["content"] not in text:
                raise ValueError("Unexpected target")
            sizes.append(len(tok.encode(text, add_special_tokens=False)))
        if len(sizes) != 180 or max(sizes) > 1024:
            raise ValueError("Unexpected training length")
        info[arm] = {"rows": len(sizes), "tokens": sum(sizes), "longest": max(sizes), "sha256": digest(p)}
    if max(r["tokens"] for r in info.values()) / min(r["tokens"] for r in info.values()) > 1.05:
        raise ValueError("Unmatched tokens")
    return info


if __name__ == "__main__":
    root = Path(sys.argv[1])
    arms = (*ARMS, "direct") if sys.argv[2:] == ["--direct"] else ARMS
    prepare(root, arms)
    (root / "training.json").write_text(json.dumps(measure(root, arms), indent=2) + "\n")
