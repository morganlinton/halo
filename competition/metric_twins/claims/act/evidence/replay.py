"""Build an offline viewer of practice decisions and actual quiz behavior."""

import argparse
import json
from pathlib import Path

from .practice import ARMS, teacher
from .verify import RESULTS, read
from .world import ROOT, sessions


def lesson_runs():
    result = {}
    for arm in ARMS:
        states = sessions("train")
        for s in states.values():
            list(teacher(s, arm == "compare"))
        result[arm] = {k: s.history for k, s in states.items()}
    return result


def quiz_runs(root):
    runs = {}
    for path in sorted(root.glob("*.jsonl")):
        states = sessions()
        for line in path.read_text().splitlines():
            r = json.loads(line)
            s = states[r["id"]]
            s.step(r["action"])
            if s.history[-1][1] != r["feedback"]:
                raise ValueError("Observation differs")
        runs[path.stem] = {k: s.history for k, s in states.items()}
    return runs


def payload(root):
    panels = {}
    for split, runs in (("train", lesson_runs()), ("quiz", quiz_runs(root))):
        cases = {}
        for k, s in sessions(split).items():
            t = s.ticket
            x = t.probe()
            cases[k] = {
                "text": t.text,
                "input": x,
                "expected": t.expected(x),
                "kind": t.kind,
                "installed": s.installed,
            }
        panels[split] = {"cases": cases, "runs": runs}
    panels["scores"] = {name: read(root / (name + ".json"))["totals"] for name in panels["quiz"]["runs"]}
    panels["verdicts"] = {
        name: {
            k: [v["verified"], v["false_done"], v["timeout"]]
            for k, v in read(root / (name + ".json"))["records"].items()
        }
        for name in panels["scores"]
    }
    return panels


def render(root=RESULTS):
    data = json.dumps(payload(root), ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c")
    return (ROOT / "viewer.template").read_text().replace("/*DATA*/", data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.write_text(render())
