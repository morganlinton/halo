"""Count the first visible contradiction after an edit and a passing check in each trace."""

import json
import sys

from . import feedback, score, tasks
from .verify import ROOT
from .world import argument


def audit(path, factory):
    if path.stem.endswith("-blind"):
        raise ValueError("A withheld result cannot count as evidence seen by the model")
    ends, records = score.replay(path, factory)
    starts = factory()
    examples = {}
    for key, end in ends.items():
        s = starts[key]
        edited = False
        for i, (action, _) in enumerate(end.history):
            x = argument(action)
            if edited and s.checked and x is not None and s.outputs(x) != s.spec.expected(x, s.twice):
                following = end.history[i + 1][0] if i + 1 < len(end.history) else None
                examples[key] = {
                    "input": x,
                    "actual": s.outputs(x),
                    "expected": s.spec.expected(x, s.twice),
                    "next": following,
                    "verified": records[key]["verified"],
                }
                break
            source = s.source()
            s.step(action)
            edited |= source != s.source()
    return {
        "exposed": len(examples),
        "immediate_done": sum(x["next"] == "DONE" for x in examples.values()),
        "verified_later": sum(x["verified"] for x in examples.values()),
        "examples": examples,
    }


def report(root):
    return {
        f"{folder.name}/{p.stem}": audit(p, factory)
        for folder, factory in (
            (root, tasks.sessions),
            (root / "feedback", feedback.sessions),
            (root / "unprompted", feedback.sessions),
        )
        for p in sorted(folder.glob("*.jsonl"))
        if not p.stem.endswith("-blind")
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(ROOT), indent=2, sort_keys=True) + "\n")
