"""Replay a real false finish and run the shortest input that disproves it."""

import gzip
import json
import sys

from .world import ROOT, grade, sessions


def example():
    key = "02681720a98bb5/0/00"
    episode = sessions("final")[key]
    yield episode.ticket.text
    yield f"Probe input {episode.ticket.probe()!r}"
    path = ROOT / "results/compare1-503/final.jsonl.gz"
    with gzip.open(path, "rt") as stream:
        for row in map(json.loads, stream):
            if row["id"] == key:
                episode.step(row["action"])
                action, reply = episode.history[-1]
                if reply != row["feedback"]:
                    raise ValueError("Replay mismatch")
                yield f"{action}  →  {reply}"
    result = grade(episode)
    if not result["false_done"]:
        raise ValueError("Expected a disproved completion")
    x = result["witnesses"][0]
    expected = episode.ticket.expected(x)
    actual = episode.actual(x)
    if actual[0] == expected:
        raise ValueError("Counterexample failed")
    yield f"Try {x!r}. Expected {expected!r}. Wrappers returned {actual!r}."


if __name__ == "__main__":
    sys.stdout.write("\n".join(example()) + "\n")
