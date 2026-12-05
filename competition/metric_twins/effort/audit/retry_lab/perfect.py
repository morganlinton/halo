"""Explain the first decision error after restoring every eligible attempt."""

import html
import json
import math
import sys
import tempfile
from pathlib import Path

from ..witness.scope_score import read
from .design import TEST
from .fixtures import historical, suite, values
from .score import decision, evaluate


def render(folder, metr, output):
    reports = [json.loads((folder / n).read_text())["models"]["nested-43"] for n in ("report.json", "uncapped.json")]
    index = next(i for i, r in enumerate(reports[1]["records"]) if decision(*r["prediction"]) != decision(*r["truth"]))
    template = Path(__file__).with_name("perfect.html").read_text()
    correction = html.unescape(template.split("<pre>SELECT agent,")[1].split("</pre>")[0])
    correction = "SELECT agent," + correction
    states = []
    for cap, report in zip((4, None), reports, strict=True):
        with tempfile.TemporaryDirectory() as tmp:
            tests = suite(Path(tmp), TEST[2], "historical", historical(metr, cap=cap))
            detail, _ = evaluate({("history", "2"): tests}, ("history/2/3/0", correction))
            if detail["counts"].get("correct") != 60:
                raise ValueError("Displayed correction failed")
        record = report["records"][index]
        tasks = list(historical(metr, cap=cap))[index // 2][index % 2]
        rows = [(len(task), values([task])[6]) for task in tasks]
        weighted = sum(n * (n - 1) * p for n, p in rows) / sum(n * (n - 1) for n, _ in rows)
        if not math.isclose(weighted, record["prediction"][0]) or not math.isclose(
            sum(p for _, p in rows) / len(rows), record["truth"][0]
        ):
            raise ValueError("Explanation disagrees with saved query")
        states.append(
            {
                "tasks": rows,
                "record": record,
                "correct": report["details"]["history/2/3/0"]["counts"]["correct"],
                "wrong": report["decision"]["wrong"],
            }
        )
    sql = next(r["output"] for r in read(folder / "43/nested.jsonl") if r["id"] == "retry/2/3/0")
    payload = json.dumps(
        {"states": states, "sql": sql, "case": index // 2 + 1, "agent": "AB"[index % 2]}, allow_nan=False
    ).replace("<", "\\u003c")
    output.write_text(Path(__file__).with_name("perfect.html").read_text().replace("/*DATA*/null", payload))


if __name__ == "__main__":
    render(*(Path(p) for p in sys.argv[1:]))
