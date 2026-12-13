"""Pair the same repairs and action counts. Change when evidence exposes the second bug."""

import argparse
import random
from pathlib import Path

from ...probe import write
from .tasks import PRACTICE, build


def trajectory(spec, twice, wrapped, recovery):
    s = build(spec, twice, wrapped, practice=True, strong=not recovery)
    actions = ["CHECK", "EDIT clean " + spec.expression(), "CHECK"]
    probe = "TRY " + repr(spec.sample(2))
    if recovery:
        actions.append(probe)
    if twice != wrapped:
        actions.extend(["EDIT display " + s.rules["display"].answer, "CHECK"])
    if not recovery:
        actions.append(probe)
    actions.append("DONE")
    for action in actions:
        yield {"messages": s.messages() + [{"role": "assistant", "content": action}]}
        s.step(action)
    if not s.score()["verified"]:
        raise ValueError(spec.name)


def lessons(recovery):
    rows = [
        r for spec in PRACTICE for w in (False, True) for t in (False, True) for r in trajectory(spec, t, w, recovery)
    ]
    random.Random(41).shuffle(rows)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    for name in ("ordinary", "recovery"):
        folder = args.out / name
        folder.mkdir(parents=True)
        write(folder / "vanilla.jsonl", lessons(name == "recovery"))
