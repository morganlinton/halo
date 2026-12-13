"""Render an offline report from the prospective comparison."""

import json
import sys
from pathlib import Path

from .prospect import HERE, QUESTIONS
from .transfer import FIXED, inputs


def render(report, output):
    data = json.loads(report.read_text())
    data["questions"] = {f"{k}-{i}": q for k, pair in QUESTIONS.items() for i, q in enumerate(pair)}
    data["fixtures"] = {k: v for k, v in inputs() if k.startswith("reference-") or k in FIXED}
    template = (HERE / "transfer.html").read_text()
    output.write_text(template.replace("/*REPORT*/", json.dumps(data).replace("<", r"\u003c")))


if __name__ == "__main__":
    render(Path(sys.argv[1]), Path(sys.argv[2]))
