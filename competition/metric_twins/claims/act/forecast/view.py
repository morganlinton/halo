"""Export a self-contained replay. Mark grader-only examples separately from observations."""

import argparse
import json
from pathlib import Path

from ..evidence.world import parse
from . import demo, offset
from .audit import final_evidence, read, replay
from .certify import factory, folders
from .tasks import ROOT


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
    extra = root.parent / "offset_results"
    for folder in (*folders(root), extra):
        for p in sorted(folder.glob("*.jsonl")):
            name = p.stem.removeprefix("scope-")
            report = read(p.with_suffix(".json"))
            if folder == extra:
                proof = report["proof"]
                states = replay(p, lambda n=name: offset.sessions(n in ("base", "program-137")))
            else:
                proof = certificates[p.stem]
                states = replay(p, factory(p.stem))
            for key, e in states.items():
                suite, k = key.split("/")
                panel = data.setdefault(suite, {"tickets": {}, "runs": {}, "scores": {}})
                panel["tickets"][k] = e.case.ticket.text
                item = trace(e, report["records"][key])
                item["proof"] = proof["exceptions"].get(key, {"status": "equivalent"})
                if item["proof"]["status"] == "different" and item["verdict"] == "Verified finish":
                    item["verdict"] = "Passed fixtures, disproved by a counterexample"
                panel["runs"].setdefault(name, {})[k] = item
                panel["scores"][name] = {**report["totals"][suite], **proof["counts"][suite]}
    if "tripled" in data:
        data["tripled"]["scripted"] = demo.example()[1].history
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    data = json.dumps(payload(ROOT / "results"), separators=(",", ":")).replace("<", "\\u003c")
    args.out.write_text((ROOT / "view.template").read_text().replace("/*DATA*/", data))
