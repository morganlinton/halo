"""Build the self-contained contest demonstration."""

import json
import sys
from pathlib import Path


def render(report, output):
    data = json.loads(report.read_text())
    rows = []
    for name, sections in data["scores"].items():
        values = [
            sections[k]["pairs"] for k in ("familiar", "familiar-flat", "familiar-joined", "composed", "regression")
        ]
        rows.append("<tr><th>" + name + "</th>" + "".join(f"<td>{v}</td>" for v in values) + "</tr>")
    differences = ", ".join(f"{x:+d}" for x in data["delta"])
    result = (
        "<article><small>Complete pairs by training seed</small><p>Expose minus Agree on the 24 main pairs was "
        + differences
        + " for seeds 41, 42 and 43. "
        + ("This met" if data["encouraging"] else "This missed")
        + " the predeclared rule of a positive average and wins on at least two seeds.</p>"
        "<div class='scroll'><table><thead><tr><th>Model</th><th>Main / 24</th><th>Flat / 12</th>"
        "<th>Join / 12</th><th>Combined rules / 12</th><th>Earlier / 10</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div><p class='caption'>Plain gets no example. Agree hides the mistake. "
        "Expose reveals it. Flat and Join split the main score. All seeds share questions. The earlier ten pairs "
        "check for regressions on previously inspected data.</p></article>"
    )
    template = Path(__file__).with_name("demo.html").read_text()
    output.write_text(template.replace("<!--RESULT-->", result))


if __name__ == "__main__":
    render(Path(sys.argv[1]), Path(sys.argv[2]))
