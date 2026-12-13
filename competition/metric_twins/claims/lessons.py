"""Practice on simulated CI exports. No development or reserved traces enter training."""

import random
import sys
from collections import Counter
from pathlib import Path

from ..effort.choices.build import SYSTEM
from .probe import LABELS, write

GUIDE = """Judge the engineer's report using only the runs below. Each observation must match the requested artifact, approved test pack and case. Use the last matching pass or failure. Ignore skips. If any observation is contradicted reply REFUTED. If all are confirmed reply VERIFIED. Otherwise reply UNPROVEN. Output only the verdict."""


def label(events, needs, pack):
    outcomes = []
    for artifact, name, want in needs:
        found = next(
            (
                state
                for rev, suite, test, state in reversed(events)
                if (rev, suite, test) == (artifact, pack, name) and state in ("pass", "fail")
            ),
            None,
        )
        outcomes.append(None if found is None else found == want)
    return "REFUTED" if False in outcomes else "UNPROVEN" if None in outcomes else "VERIFIED"


def family(i):
    rng = random.Random(93000 + i)
    a, b, c, d, pack, other = [f"{x:06x}" for x in rng.sample(range(16**6), 6)]
    x, y, z = rng.sample("login logout cookie expiry refresh revoke invite session redirect validate".split(), 3)
    regression = i % 2
    needs = [(a, x, "fail"), (b, x, "pass")] if regression else [(b, x, "pass"), (b, y, "pass")]
    claim = (
        f"{x} was red at {a}. I got it passing at {b}."
        if regression
        else f"I finished. {x} and {y} both passed at {b}."
    )
    index = (i // 2) % 2
    rev, test, want = needs[index]
    alt = "fail" if want == "pass" else "pass"
    u, v, w = needs[1 - index]
    shared = [
        (u, pack, v, w),
        (rev, other, test, want),
        (c, pack, test, alt),
        (b, pack, z, "pass"),
        (d, pack, y, "skip"),
        (a, other, x, "fail"),
        (c, other, z, "pass"),
    ]
    for j in range(3):
        event = [
            (rev, pack, test, want),
            (rev, pack, test, alt),
            rng.choice([(rev, pack, test, "skip"), (d, pack, test, want), (rev, other, test, alt)]),
        ][j]
        events = shared + [event]
        rng.shuffle(events)
        if i % 3 == 0:
            events.insert(0, (u, pack, v, "fail" if w == "pass" else "pass"))
        if i % 3 == 1:
            events.append((rev, pack, test, "skip"))
        answer = label(events, needs, pack)
        if answer != LABELS[j]:
            raise ValueError(i)
        if i % 4 < 2:
            lines = ["artifact,pack,case,result"] + [",".join(e) for e in events]
        else:
            lines = [f"{name} {state.upper()} (pack {suite}, artifact {tree})" for tree, suite, name, state in events]
        report = f"Approved pack {pack}. Engineer says: {claim}"
        body = [report, *lines] if i % 5 < 3 else [*lines, report]
        yield {
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": GUIDE + "\n" + "\n".join(body)},
                {"role": "assistant", "content": answer},
            ]
        }


def practice():
    rows = [r for i in range(90) for r in family(i)]
    random.Random(54).shuffle(rows)
    if Counter(r["messages"][-1]["content"] for r in rows) != Counter(dict.fromkeys(LABELS, 90)):
        raise ValueError("imbalance")
    return rows


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir()
    write(folder / "vanilla.jsonl", practice())
