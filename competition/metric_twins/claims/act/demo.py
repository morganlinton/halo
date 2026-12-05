"""Build an offline side-by-side walkthrough of saved coding episodes."""

import sys
from html import escape
from pathlib import Path

from .audit import audit
from .diagnose import diagnose
from .run import replay, sessions


def card(name, s, extra):
    score = s.score()
    if score["verified"]:
        verdict = "Checked and finished"
    elif score["false_done"]:
        verdict = "Claimed completion with broken code"
    elif score["timeout"]:
        verdict = "Ran out of actions"
    else:
        verdict = "Correct examples, missing final check"
    steps = "".join(f"<li><code>{escape(a)}</code><br>{escape(b)}</li>" for a, b in s.history)
    detail = escape(" · ".join(score["errors"]) or "All original examples passed.")
    if extra["example"]:
        n, x, want, got = extra["example"]
        detail += escape(f" Broader check found {n}({x!r}) returned {got!r}, expected {want!r}.")
    return f"""<article><small>{name}</small><ol>{steps}</ol><h3>{verdict}</h3>
    <pre>{escape(s.source())}</pre><p>{detail}</p><p>Independent Python checks failed {extra["mismatches"]:,} of {extra["checks"]:,}.</p></article>"""


def page(root):
    names = {"base": "Original Glimmer", "trained": "Halo trained"}
    states = {k: replay(root / (k + ".jsonl")) for k in names}
    scores = {k: audit(root / (k + ".jsonl")) for k in names}
    details = []
    for k, name in names.items():
        a = diagnose(root / (k + ".jsonl"))["totals"]
        b = scores[k]
        kept = b["panels"]["already_correct"]["solved"]
        details.append(f"""<p><b>{name}</b> used {a["actions"]} actions across the 12 repairs. It changed code {a["changed_edits"]} times, repeated unchanged edits {a["unchanged_edits"]} times and ran {a["checks"]} checks. The interface rejected {a["invalid"]} actions, including {a["multiline_invalid"]} multiline replies. On the six already working starts, {kept} still passed the original examples.</p>
        <p>A separate replay ran {a["automatic_checks"]} automatic checks and stopped at the first visible pass on {a["auto_stopped"]} repairs. Of those, {a["auto_correct"]} passed the private examples and {a["auto_broader"]} passed the broader tests.</p>""")
    rows = []
    for k, name in names.items():
        r = scores[k]["repairs"]
        rows.append(
            f"<tr><th>{name}</th><td>{r['solved']}</td><td>{r['verified']}</td><td>{r['false_done']}</td><td>{r['timeout']}</td><td>{scores[k]['broader_repairs']}</td></tr>"
        )
    options = []
    sections = []
    for i, (key, start) in enumerate(sessions().items()):
        pair, variant = map(int, key.split("-"))
        label = ("Both broken", "One already fixed", "Both already correct")[variant]
        options.append(f'<option value="{i}">Task {pair + 1} · {label}</option>')
        goals = "".join(f"<li><b>{escape(n)}</b> · {escape(r.goal)}</li>" for n, r in start.rules.items())
        cards = "".join(card(name, states[k][key], scores[k]["execution"][key]) for k, name in names.items())
        sections.append(
            f"""<section {"hidden" if i else ""}><ul>{goals}</ul><small>Starting file</small><pre>{escape(start.source())}</pre><div class="pair">{cards}</div></section>"""
        )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Did Glimmer finish the code?</title><style>
*{{box-sizing:border-box}}body{{margin:auto;background:#f5f4ec;color:#133235;max-width:1040px;padding:4vw;font:18px/1.5 system-ui}}
h1{{font-size:clamp(2.4rem,6vw,4.8rem);line-height:1.02;letter-spacing:-.05em;margin:.4em 0}}p{{max-width:74ch}}
small{{letter-spacing:.09em;text-transform:uppercase;font-weight:700;color:#08605a}}
.scroll{{overflow:auto}}table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:.7em;border-bottom:1px solid #bbc7bd}}
select{{font:inherit;padding:.6em;max-width:100%}}article{{background:white;padding:1.2em;border-radius:12px;min-width:0}}
.pair{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(340px,100%),1fr));gap:1em}}
pre,code,li{{white-space:pre-wrap;overflow-wrap:anywhere}}pre{{background:#123537;color:#f5f4ec;padding:1em;border-radius:8px}}li{{margin:.65em 0}}code{{font-weight:bold}}
</style><main><small>Morgan Linton · Halo competition · Private pilot</small>
<h1>Did Glimmer finish the code?</h1>
<p>Two Python functions. Seven chances to edit, check or stop. Both models start from the same file. Saying DONE ends the attempt. A separate Python run checks what actually works.</p>
<h2>12 attempts that needed repairs</h2>
<div class="scroll"><table><tr><th>Model</th><th>Code passes</th><th>Checked and finished</th><th>False DONE</th><th>Timed out</th><th>Passes broader tests</th></tr>{"".join(rows)}</table></div>
<p>Each column counts tasks out of 12. Categories overlap. A checked finish requires correct results, a passing check after the final edit and DONE. The broader tests are a separate stress test.</p>
<details><summary>How much did the one-action interface matter?</summary>
<p>We added this analysis after seeing the original replies. The automatic checks look at work the model already produced. They cannot tell us what the model would have done with new feedback.</p>{"".join(details)}</details>
<h2>Follow the actual actions</h2><label>Starting point <select id="case">{"".join(options)}</select></label>
{"".join(sections)}
<p>Six more attempts start with working code to test whether the model leaves it working. The examples share six requests. These are archived predictions from one training seed. The model edits restricted string expressions and gets test feedback. It cannot run a general shell. This pilot cannot establish reliability on full repositories.</p>
</main><script>document.getElementById('case').onchange=e=>document.querySelectorAll('section').forEach((s,i)=>s.hidden=i!==Number(e.target.value))</script></html>"""


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(page(Path(sys.argv[1])))
