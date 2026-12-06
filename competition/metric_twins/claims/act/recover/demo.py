"""Render individual archived coding decisions and their independent checks offline."""

import argparse
import json
from pathlib import Path

from . import dependency, installed_score, score, tasks
from .verify import BLIND, INSTALLED, PRIMARY, ROOT, read
from .world import argument


def trace(key, end, blind, installed):
    s = (dependency if installed else tasks).sessions()[key]
    steps = [
        {
            "action": "Starting files",
            "feedback": "Only the ordinary examples are visible to the model.",
            "source": s.source(),
        }
    ]
    for action, feedback in end.history:
        s.step(action)
        if blind and argument(action) is not None:
            feedback = "Outputs withheld"
        steps.append({"action": action, "feedback": feedback, "source": s.source()})
    result = s.score()
    verdict = (
        "Verified finish"
        if result["verified"]
        else "Out of actions"
        if result["timeout"]
        else "False completion"
        if result["false_done"]
        else "Final check missing"
    )
    return {
        "steps": steps,
        "verdict": verdict,
        "correct": result["solved"],
        "errors": result["errors"],
        "dependency": s.files().get("installed.py", ""),
    }


def payload(root, installed):
    cases = (dependency if installed else tasks).sessions()
    data = {}
    if installed:
        root = root / "installed"
    for name in INSTALLED if installed else PRIMARY + BLIND:
        path = root / (name + ".jsonl")
        if not path.exists():
            continue
        states = (installed_score if installed else score).replay(path)[0]
        report = read(path.with_suffix(".json"))
        totals = report["totals"] if installed else report["slices"]["all"]
        data[name] = {
            "scores": totals,
            "cases": {k: trace(k, s, name.endswith("-blind"), installed) for k, s in states.items()},
        }
    return {
        "installed": installed,
        "models": data,
        "cases": {
            k: {"goal": " ".join(r.goal + "." for r in s.rules.values()), "input": s.rules["clean"].visible[0]}
            for k, s in cases.items()
        },
    }


def render(root, installed):
    data = json.dumps(payload(root, installed), ensure_ascii=True).replace("<", "\\u003c")
    return Path(__file__).with_name("demo.template").read_text().replace("/*DATA*/", data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--installed", action="store_true")
    args = parser.parse_args()
    args.out.write_text(render(ROOT, args.installed))
