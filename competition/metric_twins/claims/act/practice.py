"""Generate supervised next actions by actually applying each reference edit."""

import random
import sys
from pathlib import Path

from ..probe import write
from .tasks import cases
from .work import Session


def teacher(s):
    if s.checked:
        return "DONE"
    if not s.history:
        return "CHECK"
    for name, rule in s.rules.items():
        if s.code[name] != rule.answer:
            return f"EDIT {name} {rule.answer}"
    return "CHECK"


def lessons():
    pairs = random.Random(41).sample(range(36), 18)
    rows = []
    for ident, rules, start in cases(True):
        if int(ident.split("-")[0]) not in pairs:
            continue
        s = Session(rules, start)
        while not s.done:
            action = teacher(s)
            rows.append({"messages": s.messages() + [{"role": "assistant", "content": action}]})
            s.step(action)
        if not s.score()["verified"]:
            raise ValueError(ident)
    random.Random(41).shuffle(rows)
    return rows


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(parents=True)
    write(root / "vanilla.jsonl", lessons())
