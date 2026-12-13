"""Build an offline two-by-two comparison from saved outputs only."""

import json
import sys
from pathlib import Path

from ..witness.scope_score import read
from . import design, score


def render(folder, output):
    report = json.loads((folder / "report.json").read_text())
    models = {}
    for name, model in report["models"].items():
        first, last = name.split("-")
        file = folder / "41" / (name + ".jsonl") if first == "base" else folder / last / (first + ".jsonl")
        rows = {}
        for row in read(file):
            key = row["id"]
            if not key.startswith("policy/"):
                continue
            detail = model["details"][key]
            rows[key] = {
                "answer": row["output"],
                "expanded": score.convert(name, key, row["output"]),
                "counts": detail["counts"],
                "example": next(iter(detail["examples"].values()), None),
            }
        models[name] = {
            "pairs": model["fresh"]["pairs"],
            "novel": model["fresh"]["pairs"] - model["fresh"]["familiar"],
            "rows": rows,
        }
    prompts = {arm: {p["id"]: p["messages"][0]["content"] for p in design.prompts(arm)} for arm in design.ARMS}
    payload = json.dumps(
        {"models": models, "prompts": prompts, "questions": design.QUIZ}, allow_nan=False, separators=(",", ":")
    ).replace("<", "\\u003c")
    output.write_text(Path(__file__).with_name("demo.html").read_text().replace("/*DATA*/null", payload))


if __name__ == "__main__":
    render(Path(sys.argv[1]), Path(sys.argv[2]))
