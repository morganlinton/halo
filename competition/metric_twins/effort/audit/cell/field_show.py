"""Make a static, inspectable report of errors on historical agent comparisons."""

import html
import json
import sys
from pathlib import Path

from ..witness.scope_score import read
from .field import SQL, prompts


def reversal(key, example):
    a, b = example["expected"]
    got = dict(example["actual"]["rows"])
    lower = key.startswith("failures-")

    def winner(x, y):
        return "A" if (x < y) == lower else "B"

    def fmt(v):
        return f"{v:,}" if lower else f"{v:.4%}"

    return (
        f"<p><strong>The query favors {winner(got['A'], got['B'])}. The recorded values favor {winner(a, b)}.</strong> "
        + ("Fewer failures wins." if lower else "Here we compare which agent has the larger fraction.")
        + " This describes one historical comparison.</p>"
        + "<table><tr><th>Agent</th><th>Query</th><th>Reference</th></tr>"
        + "".join(
            f"<tr><td>{k}</td><td>{fmt(got[k])}</td><td>{fmt(v)}</td></tr>" for k, v in zip("AB", (a, b), strict=True)
        )
        + "</table>"
    )


def render(report, folder, output):
    data = json.loads(report.read_text())
    questions = {p["id"]: p["messages"][0]["content"].splitlines()[-1] for p in prompts()}
    references = dict(zip(questions, SQL, strict=True))
    rows = []
    blocks = []
    for name, arm in data.items():
        counts = arm["totals"]
        invalid = counts.get("execution_failure", 0) + counts.get("invalid_result", 0)
        values = [
            html.escape(name),
            len(arm["solved"]),
            counts.get("correct", 0),
            counts.get("wrong_number", 0),
            counts.get("reversal", 0),
            counts.get("tie_changed", 0),
            invalid,
        ]
        rows.append("<tr>" + "".join(f"<td>{v}</td>" for v in values) + "</tr>")
        sql = {r["id"]: r["output"] for r in read(folder / (name + ".jsonl"))}
        blocks.append("<details><summary>" + html.escape(name) + "</summary>")
        for key, item in arm["details"].items():
            blocks.append(
                "<h3>"
                + html.escape(questions[key])
                + "</h3><p>Model query</p><pre>"
                + html.escape(sql[key])
                + "</pre>"
            )
            blocks.append(
                "<p>Reference query</p><pre>SELECT agent, "
                + html.escape(references[key])
                + " FROM history GROUP BY agent</pre>"
            )
            blocks.append(
                "<p>"
                + html.escape(", ".join(f"{k.replace('_', ' ')} {v}" for k, v in item["counts"].items()))
                + "</p>"
            )
            if "reversal" in item["examples"]:
                blocks.append(reversal(key, item["examples"]["reversal"]))
            for reason, example in item["examples"].items():
                detail = {
                    "cohort": example["cohort"],
                    "expected in A, B order": example["expected"],
                    "returned": example["actual"],
                }
                blocks.append(
                    "<details><summary>First "
                    + html.escape(reason.replace("_", " "))
                    + "</summary><pre>"
                    + html.escape(json.dumps(detail, indent=2))
                    + "</pre></details>"
                )
        blocks.append("</details>")
    output.write_text(
        """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Would the analyst pick the wrong agent?</title>
<style>body{margin:40px auto;max-width:980px;padding:0 20px;background:#f5f4ed;color:#133633;font:17px/1.55 system-ui}h1,h2{font:normal clamp(34px,5vw,60px)/1.08 Georgia}h2{font-size:30px}p{max-width:740px}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:9px;border-bottom:1px solid #becbc6}th:first-child,td:first-child{text-align:left}section{overflow:auto}details{background:white;padding:14px;border:1px solid #c9d6d2;border-radius:9px;margin:10px 0}summary{cursor:pointer;font-weight:bold}pre{white-space:pre-wrap;overflow-wrap:anywhere}a{color:#075749}</style>
<small>MORGAN LINTON / HALO COMPETITION</small>
<h1>Would the analyst pick the wrong agent?</h1>
<p>We asked each model 12 questions about two anonymous agents. The models saw the table definition. We ran each answer on 190 comparisons built locally from
<a href="https://github.com/METR/eval-analysis-public/tree/52cb829c7a2efb2d659285c4b1768d191d97f8d2">METR’s public evaluation records</a>.
Each comparison includes at least 30 tasks both agents attempted at least twice.</p>
<p>Correct, wrong and unusable sum to 2,280. The ranking columns describe usable answers separately. A reversal means the query put the agents in the opposite order. A tie change means it invented or erased a tie. An unusable answer cannot pick a winner. A wrong number can still preserve the ranking.</p>
<section><table><thead><tr><th>Analyst</th><th>Pairs / 6</th><th>Correct / 2,280</th><th>Wrong numbers</th><th>Reversals</th><th>Tie changes</th><th>Unusable</th></tr></thead><tbody>"""
        + "".join(rows)
        + """</tbody></table></section>
<p>A pair passes only when both questions return both numbers within tolerance on all 190 comparisons. The 2,280 executions reuse the same 12 predictions and overlapping records. This descriptive test cannot establish how a future deployment will perform.</p>
<p>Selected is the original Halo contest adapter. Plain, Agree and Expose are the three one-cell study conditions. The suffix is the training seed. The models being graded wrote the SQL. Agents A and B are the subjects of that SQL.</p>
<h2>Inspect every prediction</h2>"""
        + "".join(blocks)
        + "</html>"
    )


if __name__ == "__main__":
    render(*map(Path, sys.argv[1:]))
