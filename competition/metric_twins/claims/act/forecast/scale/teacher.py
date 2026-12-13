"""Prove feasibility, then build training rows from the training partition only."""

import argparse
import json
import random
import sys
from pathlib import Path

from ....probe import write
from ...evidence.run import digest
from .world import ARMS, ROOT, Episode, expression, grade, load, sessions, tickets


def demonstration(e, arm):
    t = e.ticket

    def act(action):
        row = {"messages": e.messages() + [{"role": "assistant", "content": action}]}
        e.step(action)
        if e.history[-1][1] == "Invalid action":
            raise ValueError(action)
        return row

    yield act("PROBE" if arm == "plain" else "PLAN " + expression(t.ops))
    for _ in range(3):
        bits = "".join(str(int(v != t.expected(t.probe()))) for v in e.observed)
        prefix = bits + " " if arm == "compare" else ""
        if bits == "00":
            yield act(prefix + "CHECK")
            yield act("DONE")
            return
        i = bits.index("1")
        # Derive the inverse from visible output. The probe has isolated source occurrences.
        a = t.letters[0]
        y = e.observed[i]
        x = t.probe()
        matches = [n for n in range(4) if x.replace(a, "~" * n + a) == y]
        if len(matches) != 1:
            raise ValueError("Cannot identify the dependency")
        n = matches[0]
        ops = ([("~" * n + a, a)] if n else []) + t.ops
        yield act(prefix + f"EDIT {t.tools[i]} " + expression(ops))
        yield act("PROBE")
    raise ValueError("Teacher failed to finish")


def verify(split):
    states = sessions(split)
    for key, e in states.items():
        t = e.ticket
        if t.direction == 0:
            other = states[key.replace("/0/", "/1/")].ticket
            if t.expected(t.probe()) == other.expected(t.probe()):
                raise ValueError("Indistinguishable requests")
        list(demonstration(e, "compare"))
        result = grade(e)
        if not result["targeted"] or not result["confirmed"]:
            raise ValueError((key, result))
        for x in ("", "neutral", "Ω", t.probe(), t.letters * 3, "~~~" + t.letters, t.letters[::-1]):
            if e.actual(x) != [t.expected(x)] * 2:
                raise ValueError("Independent oracle mismatch")
    return {
        "pairs": len(states) // 8,
        "requests": len(states) // 4,
        "verified_installations": len(states),
        "working_controls": len(states) // 4,
        "sha256": digest(ROOT / (split + ".json")),
    }


def lessons(arm):
    rows = []
    for i, (_, t) in enumerate(tickets(load("train"))):
        # Same installation for both directions. Cross depth and working flags.
        flags = (i // 8 + i // 2) % 4
        e = Episode(t, divmod(flags, 2))
        rows.extend(demonstration(e, arm))
    random.Random(73).shuffle(rows)
    return rows


def prepare(root):
    return balance(root, ARMS, lessons)


def balance(root, arms, make_rows):
    from transformers import AutoTokenizer  # noqa: PLC0415

    from .....muse.predict import MODEL, REVISION, TEMPLATE  # noqa: PLC0415

    root.mkdir(parents=True)
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    tok.chat_template = TEMPLATE.read_text()
    data = {}
    for arm in arms:
        rows = make_rows(arm)
        texts = [tok.apply_chat_template(r["messages"], tokenize=False) for r in rows]
        marker = "<|start|>assistant to=user<|message|>"
        if any(
            t.count(marker) != 1 or marker + r["messages"][-1]["content"] not in t
            for t, r in zip(texts, rows, strict=True)
        ):
            raise ValueError("Wrong completion boundary")
        lengths = [len(tok.encode(t, add_special_tokens=False)) for t in texts]
        targets = [len(tok.encode(t.split(marker)[1], add_special_tokens=False)) for t in texts]
        if max(lengths) > 1024 or max(targets) > 96:
            raise ValueError((max(lengths), max(targets)))
        data[arm] = (rows, lengths, targets)
    budget = max(sum(v[1]) for v in data.values())
    stats = {}
    for arm, (rows, sizes, targets) in data.items():
        order = list(range(len(rows)))
        rng = random.Random(97)
        # Complete every demonstration before repeating rows to balance formatted token totals.
        extras = order.copy()
        rng.shuffle(extras)
        total = sum(sizes)
        while total < budget or len(order) % 18:
            i = extras.pop()
            order.append(i)
            total += sizes[i]
        rng.shuffle(order)
        folder = root / arm
        folder.mkdir()
        path = folder / "vanilla.jsonl"
        write(path, [rows[i] for i in order])
        stats[arm] = {
            "unique_positions": len(rows),
            "rows": len(order),
            "tokens": total,
            "completion_tokens": sum(targets[i] for i in order),
            "longest": max(sizes),
            "longest_completion": max(targets),
            "sha256": digest(path),
        }
    totals = [v["tokens"] for v in stats.values()]
    if max(totals) > 1.01 * min(totals):
        raise ValueError("Unmatched budgets")
    (root / "training.json").write_text(json.dumps(stats, sort_keys=True, indent=2) + "\n")
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", type=Path)
    args = parser.parse_args()
    result = prepare(args.prepare) if args.prepare else {s: verify(s) for s in ("train", "dev", "final")}
    sys.stdout.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
