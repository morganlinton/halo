"""Export a self-contained replay. Mark grader-only examples separately from observations."""

import argparse
import json
from pathlib import Path

from ..evidence.world import parse
from . import executable, scope
from .audit import final_evidence, read, replay
from .tasks import ROOT, sessions


def example(s, x):
    return {"input": x, "expected": s.ticket.expected(x), "actual": s.outputs(x)}


def trace(e, r):
    s = e.case
    counter = next((x for x in s.ticket.private() if s.outputs(x) != (s.ticket.expected(x),) * 2), None)
    return {
        "prediction": e.forecast,
        "steps": [[a, "withheld" if s.blind and parse(a)[1] == "PROBE" else v] for a, v in e.history],
        "final": example(s, s.ticket.probe()),
        "counter": None if counter is None else example(s, counter),
        "code": s.code,
        "verdict": "Verified finish"
        if r["verified"]
        else "False completion"
        if r["false_done"]
        else "Out of actions"
        if r["timeout"]
        else "Missing final check",
        "agreement": final_evidence(e),
    }


def payload(root):
    data = {}
    certificates = read(root / "certificates.json")
    for folder in (root, root / "follow", root.parent / "pilot"):
        for p in sorted(folder.glob("*.jsonl")):
            paired = p.stem.startswith("scope-")
            name = p.stem.removeprefix("scope-")
            report = read(p.with_suffix(".json"))
            for key, e in replay(
                p, scope.sessions if paired else executable.sessions if name == "program-137" else sessions
            ).items():
                suite, k = key.split("/")
                panel = data.setdefault(suite, {"tickets": {}, "runs": {}, "scores": {}})
                panel["tickets"][k] = e.case.ticket.text
                item = trace(e, report["records"][key])
                item["proof"] = certificates[p.stem]["exceptions"].get(key, {"status": "equivalent"})
                panel["runs"].setdefault(name, {})[k] = item
                panel["scores"][name] = report["totals"][suite]
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    data = json.dumps(payload(ROOT / "results"), separators=(",", ":")).replace("<", "\\u003c")
    args.out.write_text((ROOT / "view.template").read_text().replace("/*DATA*/", data))
