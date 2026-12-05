"""Generate a static side-by-side replay with the actual Python observations."""

import sys
from html import escape
from pathlib import Path

from ..score import read
from .data import build
from .score import report


def render(folder):
    tasks = build(False)
    scores = report(folder)
    columns = []
    replies = {}
    for model, title in [("base", "Original"), ("trained", "Halo")]:
        rows = read(folder / (model + ".jsonl"))
        for mode in ("direct", "free"):
            s = scores[model][mode]
            label = title + " · " + mode
            columns.append(
                f"<tr><th>{label}</th><td>{len(s['complete'])}</td><td>{s['correct']}</td><td>{s['false_approval']}</td><td>{s['missed_approval']}</td><td>{s['invalid']}</td><td>{s['tokens']:,}</td></tr>"
            )
            replies[label] = {
                r["id"].split("/")[1]: "Token limit" if r["capped"] else r["output"] or "No reply"
                for r in rows
                if r["id"].startswith(mode + "/")
            }
    sections = []
    for group in sorted({t["group"] for t in tasks}):
        parts = []
        for t in tasks:
            if t["group"] != group:
                continue
            code = t["messages"][0]["content"].split("\n\n", 1)[1]
            truth = f"{t['old']} {t['new']} {t['label']}"
            answers = "".join(
                f"<p>{name} <code>{escape(values[t['id']])}</code></p>" for name, values in replies.items()
            )
            parts.append(
                f"<section><pre>{escape(code)}</pre><details><summary>Reveal execution and replies</summary><p>Python <b>{truth}</b></p>{answers}</details></section>"
            )
        sections.append(f"<article><h2>{escape(group.capitalize())}</h2><div>{''.join(parts)}</div></article>")
    return (
        """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Show the values · Morgan Linton</title>
<style>body{margin:40px auto;padding:0 4%;max-width:1000px;color:#15383c;background:#f7f6ef;font:18px/1.5 system-ui}h1,h2{font:normal clamp(34px,5vw,50px)/1.1 Georgia}h2{font-size:29px}article div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(330px,100%),1fr));gap:15px}section{background:white;padding:18px;border-radius:12px;min-width:0}pre,code{white-space:pre-wrap;overflow-wrap:anywhere;font-size:16px}code{display:block}summary{cursor:pointer;color:#075f53;text-decoration:underline}summary:focus-visible{outline:3px solid orange}aside{overflow:auto}table{border-collapse:collapse;background:#15383c;color:white;width:100%}td,th{padding:12px;text-align:left;border-bottom:1px solid #799396}p{max-width:74ch}</style>
<main><small>Morgan Linton · White Circle Halo Competition · Private study</small>
<h1>Show me what the test saw</h1>
<p>Both tests pass after each patch. Only one would have caught the old bug. Can Glimmer tell which one and predict both numbers? Open either result to see the value before, the value after and the verdict. CAUGHT means the old assertion failed. MISSED means it passed too.</p>
<aside><table><thead><tr><th>Glimmer</th><th>Pairs /20</th><th>Fully right /40</th><th>False approvals /20</th><th>Missed good tests /20</th><th>Invalid /40</th><th>Tokens</th></tr></thead><tbody>"""
        + "".join(columns)
        + """</tbody></table></aside>
<p>A pair requires both values and both verdicts to be correct across its two tests. Direct asks for an immediate reply. Free lets the model decide whether to reason internally. Each has a 2,048-token ceiling. Invalid replies count as misses. Withholding every approval would miss all twenty good tests.</p>
<p>Halo trained a separate Glimmer adapter on 270 small examples. Python executed these hand-written cases. This is a one-seed diagnostic with shared instructions. It cannot isolate the effect of asking for values from the effect of additional training. The page replays saved answers offline.</p>"""
        + "".join(sections)
        + "</main></html>"
    )


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(render(Path(__file__).parent / "results"))
