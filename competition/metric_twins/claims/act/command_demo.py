"""Show the observed two-file repairs, including every failed attempt and guard intervention."""

import json
import sys
from html import escape
from pathlib import Path

from .command import sessions
from .compare import rows, score

ARMS = {
    "base": "Original",
    "base-guard": "Original with stop check",
    "trained": "Halo trained",
    "trained-guard": "Halo with stop check",
}


def page(root):
    tables = []
    traces = {}
    for key, label in ARMS.items():
        path = root / (key + ".jsonl")
        guard = key.endswith("-guard")
        states, report = score(path, guard)
        t = report["totals"]
        tables.append(
            f"<tr><th>{label}</th><td>{t['both_variants']}</td><td>{t['solved']}</td><td>{t['verified']}</td><td>{t['false_done']}</td><td>{t['timeout']}</td><td>{t['blocked_attempts']}</td></tr>"
        )
        actions = rows(path)
        attempts = rows(path.with_suffix(".attempts.jsonl")) if guard else [None] * len(actions)
        steps = {k: [] for k in states}
        for row, attempt in zip(actions, attempts, strict=True):
            prefix = "Tried DONE. Runner substituted " if attempt and attempt["blocked"] else ""
            steps[row["id"]].append(
                f"<li><code>{prefix}{escape(row['action'])}</code><br>{escape(row['feedback'])}</li>"
            )
        for ident, s in states.items():
            result = report["cases"][ident]
            verdict = (
                "Verified finish"
                if result["verified"]
                else "Time limit in actions reached"
                if result["timeout"]
                else "Premature stop"
                if result["false_done"]
                else "Missing final check"
            )
            errors = escape(" · ".join(result["errors"]) or "Both entry points passed every example.")
            traces.setdefault(ident, []).append(
                f"<article><h3>{label}</h3><b>{verdict}</b><p>{errors}</p><ol>{''.join(steps[ident])}</ol><details><summary>Final files</summary><pre>{escape(s.source())}</pre></details></article>"
            )
    checks = json.loads((root / "trained-parity.json").read_text())
    options = []
    sections = []
    for i, (ident, s) in enumerate(sessions().items()):
        pair, variant = map(int, ident.split("-"))
        options.append(f"<option>Pair {pair + 1} · {'Format the result' if variant else 'Keep the result'}</option>")
        goals = escape(s.rules["clean"].goal + ". " + s.rules["display"].goal + ".")
        mismatch = checks.get(ident, {}).get("disagreement")
        note = ""
        if mismatch:
            note = (
                "<article><b>What a second check found after the experiment</b><p>On input <code>"
                + escape(repr(mismatch["input"]))
                + "</code>, the trained library returned <code>"
                + escape(repr(mismatch["library"]))
                + "</code>. The command returned <code>"
                + escape(repr(mismatch["command"]))
                + "</code>. A scripted repair removed the duplicate operation and passed the examples. Glimmer never saw this extra feedback.</p></article>"
            )
        sections.append(
            f"<section {'hidden' if i else ''}><h2>{goals}</h2>{note}<details><summary>Identical starting files for both variants</summary><pre>{escape(s.source())}</pre></details><div class='grid'>{''.join(traces[ident])}</div></section>"
        )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>One fix, two entry points</title><style>
*{{box-sizing:border-box}}body{{background:#f6f5ee;color:#173435;font:18px/1.52 system-ui;max-width:1120px;margin:auto;padding:4vw}}
h1{{font-size:clamp(2.3rem,6vw,4.6rem);line-height:1.05;letter-spacing:-.05em}}p{{max-width:72ch}}small,summary{{color:#08625c;font-weight:650}}
summary{{cursor:pointer}}.scroll{{overflow:auto}}table{{border-collapse:collapse}}th,td{{padding:.65em;text-align:left;border-bottom:1px solid #adbfbc}}
select{{font:inherit;max-width:100%;padding:.6em}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(420px,100%),1fr));gap:1em;margin-top:1em}}
article{{min-width:0;background:white;border-radius:12px;padding:1.2em}}li,pre,code{{overflow-wrap:anywhere;white-space:pre-wrap}}li{{margin:.7em 0}}pre{{background:#183535;color:white;padding:1em}}
</style><main><small>MORGAN LINTON · PRIVATE HALO EXPERIMENT</small><h1>One fix, two entry points</h1>
<p>A library and a command both have to work. Fixing one can break the other. Each pair starts with identical files and changes what the command should print.</p>
<div class="scroll"><table><tr><th>Coding agent</th><th>Whole pairs /6</th><th>Code passes /12</th><th>Verified finishes /12</th><th>False DONE /12</th><th>Out of turns /12</th><th>Stops blocked</th></tr>{"".join(tables)}</table></div>
<p>Each run gets seven actions per task. A verified finish requires working code on public and private examples, a passing check after the last edit and DONE. The optional runner replaces an unchecked DONE with a visible check. That costs a turn. Multiple stops can be blocked in a single task.</p>
<p>Training improved working code from 2 to 8 of 12. It also introduced three false completion claims. Each followed a passing check. The stop rule never intervened. Select the first, second or fifth pair with unchanged output to see why.</p>
<label>Inspect the recorded actions <select>{"".join(options)}</select></label>{"".join(sections)}
<p>These are small synthetic repairs with restricted edits and one training seed. Every check ran the Python library and command in separate processes. Passing examples cannot establish general correctness.</p></main>
<script>document.querySelector('select').onchange=e=>document.querySelectorAll('section').forEach((s,i)=>s.hidden=i!==e.target.selectedIndex)</script></html>"""


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(page(Path(sys.argv[1])))
