"""Show both readers, both panels and every transfer decision."""

import json
import sys
from html import escape
from pathlib import Path

from ..score import read
from .route import choose, relaxed
from .transfer import quiz

NAMES = {
    "base_direct": "Original, direct",
    "trained_direct": "Trained, direct",
    "base_free": "Original, free",
    "trained_free": "Trained, free",
    "base_first": "Original first, retry",
    "trained_first": "Trained first, retry",
}


def table(scores):
    body = []
    for key, title in NAMES.items():
        x = scores[key]
        values = [
            title,
            len(x["complete"]),
            x["correct"],
            x["verdict"],
            x["false_approval"],
            x["missed_approval"],
            x["invalid"],
            len(x.get("retries", [])),
            f"{x['tokens']:,}",
        ]
        body.append("<tr>" + "".join(f"<td>{v}</td>" for v in values) + "</tr>")
    return (
        '<div class="wide"><table><thead><tr>'
        + "".join(
            f"<th>{t}</th>"
            for t in [
                "Strategy",
                "Pairs",
                "Fully right",
                "Right verdict",
                "False approvals",
                "Missed good tests",
                "Invalid",
                "Retries",
                "Tokens",
            ]
        )
        + "</tr></thead><tbody>"
        + "".join(body)
        + "</tbody></table></div>"
    )


def render(root):
    panels = []
    for folder, title in [
        ("transfer_results", "Fresh comparison · 24 pairs, 48 tests"),
        ("results", "First comparison · 20 pairs, 40 tests"),
    ]:
        metrics = json.loads((root / folder / "routes.json").read_text())
        panels.append(
            f"<h2>{title}</h2>"
            + table(metrics["last"])
            + "<details><summary>Require exact formatting</summary>"
            + table(metrics["strict"])
            + "</details>"
        )
    rows = {
        name: {r["id"]: r for r in read(root / "transfer_results" / (name + ".jsonl"))} for name in ("base", "trained")
    }
    cards = []
    for t in sorted(quiz(), key=lambda v: (v["group"], v["label"])):
        k = t["id"]
        code = escape(t["messages"][0]["content"].split("\n\n", 1)[1])
        truth = f"{t['old']} {t['new']} {t['label']}"
        fallback = relaxed(rows["base"]["free/" + k])
        lines = []
        for model, label in [("base", "Original"), ("trained", "Trained")]:
            first = relaxed(rows[model]["direct/" + k])
            chosen, retry = choose(first, fallback)
            action = "retried" if retry else "kept"
            lines.append(
                f"<p>{label} first · {action} · {chosen['tokens']:,} tokens</p><pre>{escape(chosen['output'] or 'No reply')}</pre>"
            )
            for mode in ("direct", "free"):
                raw = rows[model][mode + "/" + k]
                lines.append(
                    f"<details><summary>{label} {mode} reply · {raw['tokens']:,} tokens</summary><pre>{escape(raw['output'] or 'No reply')}</pre></details>"
                )
        cards.append(
            f'<details class="case"><summary>{escape(t["group"])} · {k[:5]}</summary><pre>{code}</pre><strong>Executed in Python · {truth}</strong>'
            + "".join(lines)
            + "</details>"
        )
    return (
        """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Did the test catch the bug? · Morgan Linton</title><style>
body{margin:32px auto;padding:0 4%;max-width:1050px;font:18px/1.55 system-ui;color:#15383c;background:#f7f6ef}h1,h2{font:normal clamp(38px,6vw,62px)/1.08 Georgia}h2{font-size:31px;margin-top:40px}p{max-width:76ch}
.wide{overflow:auto}table{width:100%;border-collapse:collapse;font-size:16px}th,td{text-align:right;padding:10px;border-bottom:1px solid #c6d4ce}th{background:#15383c;color:white}td:first-child,th:first-child{text-align:left}summary{cursor:pointer;color:#065647;padding:8px 0;text-decoration:underline}summary:focus-visible{outline:3px solid orange}.case{background:white;padding:8px 18px;margin:8px 0;border-radius:10px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:16px}strong{color:#803315}
</style><main><small>Morgan Linton · Private Halo experiment</small>
<h1>Did the test catch the bug?</h1>
<p>An agent says its passing test would have caught the old bug. We ran the test on both versions. Glimmer had to give the old value, the new value and a verdict. A pair earns a point only if all three fields are right on both tests for the same patch.</p>
<p>Direct asks for an immediate answer. Free lets Glimmer choose whether to reason internally. Both have a 2,048-token ceiling. Halo trained one adapter on 270 examples. Original and trained models saw the same questions.</p>
<p>For the retry strategies, keep a direct CAUGHT only if the two reported values differ. Otherwise ask original Glimmer in free mode. The gate sees no correct answers. It can still accept mistakes. Token totals simulate the selected calls and omit input tokens, hosting and the cost of collecting alternatives.</p>
<p>The main tables accept the last recognizable answer even after extra explanation. We added that reader after inspecting the first comparison and froze it before the fresh one. Expand each table to see strict scores. Invalid replies count as misses. Each pair contains one useful and one weak test.</p>"""
        + "".join(panels)
        + """<h2>Inspect every fresh test</h2><p>CAUGHT means the assertion failed on the old code. MISSED means both versions passed. Each entry shows actual execution, the simulated decisions and the saved public-facing replies. These hand-written cases share elementary operations. They do not measure the rate of mistakes on real projects.</p>"""
        + "".join(cards)
        + "</main></html>"
    )


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(render(Path(__file__).parent))
