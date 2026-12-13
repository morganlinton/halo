"""Build a portable historical replay. Embed only aggregate values and model outputs."""

import json
import math
import sys
from pathlib import Path
from statistics import mean

from ..witness.scope_score import read
from .design import QUESTIONS, TEST, query
from .fixtures import historical, values


def render(folder, output, metr):
    report = json.loads((folder / "report.json").read_text())
    evidence = []
    for groups in historical(metr):
        for tasks in groups:
            evidence.append([[len(rows), v[6], v[4]] for rows in tasks for v in [values([rows])]])
    models = {}
    for name, arm in report["models"].items():
        for record, tasks in zip(arm["records"], evidence, strict=True):
            if not all(
                math.isclose(mean(row[i + 1] for row in tasks), v, abs_tol=1e-10)
                for i, v in enumerate(record["truth"])
            ):
                raise ValueError("Displayed task breakdown does not match the reference")
        label, _, seed = name.partition("-")
        if label in ("nested", "staged"):
            path = folder / seed / (label + ".jsonl")
        else:
            path = folder / "41" / (name + ".jsonl")
        sql = {r["id"]: r["output"] for r in read(path)}
        models[name] = {
            "rows": arm["records"],
            "checked": arm["checker"]["passed"],
            "sql": [sql[k] for k in ("retry/2/3/0", "retry/2/2/0")],
            "pairs": arm["retry"]["pairs"],
            "novel": arm["retry"]["novel"],
            "arc": arm["arc"]["correct"],
            "dev": arm["dev_pairs"],
        }
    example = [(TEST[2].prompt(QUESTIONS[j][0], True), query(TEST[2], QUESTIONS[j][1], "staged")) for j in (6, 4)]
    payload = json.dumps(
        {"models": models, "example": example, "evidence": evidence}, allow_nan=False, separators=(",", ":")
    ).replace("<", "\\u003c")
    output.write_text(Path(__file__).with_name("demo.html").read_text().replace("/*DATA*/null", payload))


if __name__ == "__main__":
    render(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
