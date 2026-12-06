"""Render individual archived coding decisions and their independent checks offline."""

import argparse
import json
from pathlib import Path

from . import dependency, expectation, feedback, installed_score, score, tasks
from .verify import BLIND, INSTALLED, PRIMARY, ROOT, read
from .world import argument


def trace(key, end, blind, factory, prediction=None):
    s = factory()[key]
    steps = [
        {
            "action": "Starting files",
            "feedback": "Only the ordinary examples are visible to the model.",
            "source": s.source(),
        }
    ]
    for action, observation in end.history:
        s.step(action)
        if blind and argument(action) is not None:
            observation = "Outputs withheld"
        if prediction and argument(action) is not None:
            observation = f"Predicted before execution: {prediction['answer']} · Actual: {observation}"
            prediction = None
        steps.append({"action": action, "feedback": observation, "source": s.source()})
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


def payload(root, installed, runtime=False, predict=False):
    runtime = runtime or predict
    factory = (expectation if predict else feedback if runtime else dependency if installed else tasks).sessions
    cases = factory()
    data = {}
    names = INSTALLED if installed else PRIMARY + BLIND
    extra = root / "unprompted"
    if runtime:
        root = root / ("expectation" if predict else "feedback")
        names = sorted(p.stem for p in root.glob("*.jsonl"))
    elif installed:
        root = root / "installed"
        extra = extra / "transfer"
    paths = {n: root / (n + ".jsonl") for n in names}
    if (runtime or installed) and not predict:
        for path in sorted(extra.glob("*.jsonl")):
            paths[path.stem + ("-nohint" if runtime else "")] = path
    for name, path in paths.items():
        if not path.exists():
            continue
        states = (
            score.replay(path, factory)[0] if runtime else (installed_score if installed else score).replay(path)[0]
        )
        report = read(path.with_suffix(".json"))
        totals = report["totals"] if installed or runtime else report["slices"]["all"]
        predictions = read(path.with_suffix(".predictions.json")) if predict else {}
        data[name] = {
            "scores": totals,
            "cases": {k: trace(k, s, name.endswith("-blind"), factory, predictions.get(k)) for k, s in states.items()},
        }
    return {
        "installed": installed or runtime,
        "runtime": runtime,
        "predict": predict,
        "models": data,
        "cases": {
            k: {"goal": " ".join(r.goal + "." for r in s.rules.values()), "input": s.rules["clean"].visible[0]}
            for k, s in cases.items()
        },
    }


def render(root, installed, runtime=False, predict=False):
    data = json.dumps(payload(root, installed, runtime, predict), ensure_ascii=True).replace("<", "\\u003c")
    return Path(__file__).with_name("demo.template").read_text().replace("/*DATA*/", data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--installed", action="store_true")
    parser.add_argument("--feedback", action="store_true")
    parser.add_argument("--predict", action="store_true")
    args = parser.parse_args()
    args.out.write_text(render(ROOT, args.installed, args.feedback, args.predict))
