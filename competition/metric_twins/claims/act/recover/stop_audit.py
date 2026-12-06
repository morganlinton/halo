"""Count the first visible contradiction after an edit and a passing check in each trace."""

import json
import sys

from . import expectation, feedback, score, tasks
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


def contradictions(folder):
    cases = {}
    for path in sorted(folder.glob("predict-*.jsonl")):
        states = expectation.sessions()
        predictions = json.loads(path.with_suffix(".predictions.json").read_text())
        ends, _ = score.replay(path, expectation.sessions)
        for k, p in predictions.items():
            s = states[k]
            try:
                predicted = json.loads(p["answer"])
            except ValueError:
                continue
            for i, (action, _) in enumerate(ends[k].history):
                x = argument(action)
                if x is None:
                    s.step(action)
                    continue
                expected = list(s.spec.expected(x, s.twice))
                if predicted == expected and list(s.outputs(x)) != expected:
                    following = ends[k].history[i + 1 :]
                    cases[path.stem + "/" + k] = {
                        "input": x,
                        "expected": expected,
                        "actual": s.outputs(x),
                        "next": following[0][0] if following else None,
                    }
                break
    return cases


def report(root):
    data = {
        f"{folder.name}/{p.stem}": audit(p, factory)
        for folder, factory in (
            (root, tasks.sessions),
            (root / "feedback", feedback.sessions),
            (root / "unprompted", feedback.sessions),
        )
        for p in sorted(folder.glob("*.jsonl"))
        if not p.stem.endswith("-blind")
    }

    data["correct_prediction_wrong_output"] = contradictions(root / "expectation")
    return data


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(ROOT), indent=2, sort_keys=True) + "\n")
