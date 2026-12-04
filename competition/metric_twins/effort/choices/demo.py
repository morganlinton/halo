"""Assemble a portable, offline viewer from the recorded development answers."""

import argparse
import json
from pathlib import Path

from .routing import from_display
from .score import grade, parse, read


def render(gold, results):
    data = read(gold)
    models = {}
    for name in ("plain", "strong", "ordinary", "contrast", "examples", "ordinary-examples", "contrast-examples"):
        outputs = read(results / (name + ".jsonl"))
        grade(data, outputs)
        models[name] = {x["id"]: x["output"] for x in outputs}
    cases = {}
    for row in sorted(data, key=lambda x: x["id"]):
        group, _ = row["id"].rsplit("-", 1)
        lines = row["body"].splitlines()
        case = cases.setdefault(group, {"family": row["family"], "facts": lines[-4:-1], "questions": []})
        if case["family"] == "budget":
            case["route"] = from_display(case["facts"])
        expected = parse(row["answer"])
        answers = []
        for outputs in models.values():
            raw = outputs[row["id"]]
            got = parse(raw)
            status = (
                "Exact"
                if got == expected
                else "Format"
                if not got
                else "Numbers off"
                if got[0] == expected[0]
                else "Wrong decision"
            )
            answers.append([raw, status])
        case["questions"].append([lines[-1], row["answer"], answers])
    payload = json.dumps(list(cases.values())).replace("<", r"\u003c")
    return Path(__file__).with_name("viewer.html").read_text().replace("/*DATA*/[]", payload)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("gold", "results", "output"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    a.output.write_text(render(a.gold, a.results))
