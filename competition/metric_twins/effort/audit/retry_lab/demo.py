"""Build a portable historical replay. Embed only aggregate values and model outputs."""

import json
import sys
from pathlib import Path

from ..witness.scope_score import read
from .design import QUESTIONS, TEST, query


def render(folder, output):
    report = json.loads((folder / "report.json").read_text())
    models = {}
    for name, arm in report["models"].items():
        label, _, seed = name.partition("-")
        if label in ("nested", "staged"):
            path = folder / seed / (label + ".jsonl")
        else:
            path = folder / "41" / (name + ".jsonl")
        sql = {r["id"]: r["output"] for r in read(path)}
        models[name] = {
            "rows": arm["records"],
            "sql": [sql[k] for k in ("retry/2/3/0", "retry/2/2/0")],
            "pairs": arm["retry"]["pairs"],
            "novel": arm["retry"]["novel"],
            "arc": arm["arc"]["correct"],
            "dev": arm["dev_pairs"],
        }
    example = [(TEST[2].prompt(QUESTIONS[j][0], True), query(TEST[2], QUESTIONS[j][1], "staged")) for j in (6, 4)]
    payload = json.dumps({"models": models, "example": example}, allow_nan=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    output.write_text(Path(__file__).with_name("demo.html").read_text().replace("/*DATA*/null", payload))


if __name__ == "__main__":
    render(Path(sys.argv[1]), Path(sys.argv[2]))
