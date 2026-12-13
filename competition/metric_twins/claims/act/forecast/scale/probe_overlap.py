"""Check literal reuse and operation sequences under consistent character renaming."""

import json
import sys

from . import fresh, world
from .expected_check import candidate, plans


def shape(ticket):
    names = {}

    def rename(value):
        if value in ("lead", "tail"):
            return value
        return tuple(names.setdefault(c, len(names)) for c in value)

    return tuple(tuple(map(rename, op)) for op in ticket.ops)


def audit():
    groups = {s: [t for _, t in world.tickets(world.load(s))] for s in ("train", "dev", "final")}
    groups["transfer"] = {e.ticket for e in fresh.sessions().values()}
    overlap = {}
    seen = []
    for name, rows in groups.items():
        overlap[name] = {"requests": len(rows)}
        for field, key in (("text", lambda t: t.text), ("probe", lambda t: t.probe()), ("shape", shape)):
            previous = {key(t) for t in seen}
            overlap[name][field] = sum(key(t) in previous for t in rows)
        seen.extend(rows)
    prior = {shape(t) for s in ("train", "dev", "final") for t in groups[s]}
    root = world.ROOT / "fresh_results"
    guide = plans(root / "guided.jsonl.gz")
    counts = [0, 0, 0]
    missed = set()
    for k, w in fresh.replay_writer(root / "writer-partial.jsonl.gz").items():
        if shape(w.ticket) in prior:
            continue
        patch, _ = candidate(w, guide[k.rsplit("/", 1)[0] + "/00"], 0, direct=True)
        if patch is None:
            counts[2] += 1
            continue
        x = w.ticket.probe()
        if patch.actual(x) != [w.ticket.expected(x)] * 2:
            raise ValueError("The perfect-answer check changed this subset")
        wrong = world.grade(patch)["false_done"]
        counts[int(wrong)] += 1
        if wrong:
            missed.add(w.ticket.text)
    return overlap, counts, len(missed)


if __name__ == "__main__":
    sys.stdout.write(json.dumps(audit()) + "\n")
