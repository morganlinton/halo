"""Replay a selected failure on the smallest valid logs for three review outcomes."""

import json
import sys
import tempfile
from html import escape
from pathlib import Path

from . import score

KEY = "invoice/10/1"
CASES = [
    ("Tests pass, reviewer merges", [(1, 1)], "1 / 1", "100%"),
    ("Tests pass, reviewer declines", [(1, 0)], "0 / 1", "0%"),
    ("Tests fail three times", [(0, 0)] * 3, "0 / 0", "Undefined"),
]


def replay(folder):
    histories = [
        [("zephyr-1", "A", "low", "1", i, ok, merged, 10) for i, (ok, merged) in enumerate(attempts, 1)]
        for _, attempts, _, _ in CASES
    ]
    outputs = {}
    with tempfile.TemporaryDirectory() as tmp:
        paths, expected = score.build(Path(tmp), histories)
        for name in ("base", "long"):
            sql = score.unwrap(score.read(folder, name)[KEY]["output"])
            rows = score.execute(paths["invoice"], sql)
            if any(v.get("columns") != 3 or len(v["rows"]) != 1 or v["rows"][0][:2] != ["A", "low"] for v in rows):
                raise ValueError("Unexpected result shape")
            outputs[name] = (sql, [v["rows"][0][2] for v in rows])
        if [v[10]["rows"][0][2] for v in expected] != [1, 0, None]:
            raise ValueError("Reference changed")
    return outputs


def render(folder):
    data = replay(folder)
    if data["base"][1] != [1, None, None] or data["long"][1] != [1, 0, None]:
        raise ValueError("Update the demonstration if predictions change")
    report = json.loads((folder / "report.json").read_text())
    if report["tiny"]["base"][KEY] != "." or "x" not in report["scoring"]["base"][KEY]:
        raise ValueError("Expected a false acceptance")
    sweep = json.loads((folder / "sensitivity.json").read_text())
    bars = ""
    for name, label in [("base", "Original first"), ("selected", "Trained first")]:
        for size, title in [("one", "one example"), ("two", "two examples")]:
            counts = sweep[name][size]["promising"]
            n, total = counts["1"], sum(counts.values())
            bars += f'<p>{label}, {title} · <b>{n:,} / {total:,}</b></p><div class="bar"><div style="width:{100 * n / total:.3f}%"></div></div>'
    choices = panels = ""
    for i, (title, _, ratio, answer) in enumerate(CASES):
        choices += (
            f'<input type="radio" id="c{i}" name="case" {"checked" if not i else ""}><label for="c{i}">{title}</label>'
        )
        values = ["NULL" if row[1][i] is None else f"{row[1][i]:.0%}" for row in data.values()]
        panels += f'<section class="s{i}"><small>Merged / passed</small><h2>{ratio} → {answer}</h2><p>Short answer <b>{values[0]}</b></p><p>Long answer <b>{values[1]}</b></p></section>'
    queries = "".join(
        f"<details><summary>{title} SQL</summary><pre>{escape(sql)}</pre></details>"
        for title, (sql, _) in zip(["Short", "Long"], data.values(), strict=True)
    )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Zero or missing? · Metric Twins</title>
<style>
body{{margin:3em auto;padding:0 5%;max-width:740px;background:#faf8f0;color:#153830;font:18px/1.55 system-ui}}
h1,h2{{font:normal clamp(32px,6vw,54px)/1.1 Georgia}}h2{{font-size:34px}}
fieldset{{border:0;padding:0;margin:1.5em 0;min-width:0}}legend,small{{font-weight:bold}}
label,summary{{cursor:pointer}}label{{padding:9px;display:inline-block;width:83%}}input:checked+label{{text-decoration:underline;font-weight:bold}}
section{{display:none;background:#153830;color:white;padding:22px;border-radius:14px;margin-top:12px}}
#c0:checked~.s0,#c1:checked~.s1,#c2:checked~.s2{{display:block}}
section b{{color:#ffbd81}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px}}
.bar{{background:#e3e4db}}.bar div{{background:#11725b;height:14px}}
</style><main><small>Metric Twins · A recorded mistake</small>
<h1>Did nobody pass, or did nobody get merged?</h1>
<p>One issue. One coding agent. Among issues that passed automated tests, what fraction did a reviewer merge?</p>
<fieldset><legend>Change what happened</legend>{choices}{panels}</fieldset>
<p>Choose the second outcome. We know the answer is zero. The short query returns NULL, the same answer it gives when no issue passed. A dashboard that skips missing values could hide a real zero.</p>
<p>Both queries came from original Muse Glimmer. The short query checks whether the top of the fraction is zero. It should check the bottom. The long answer fixes this case. These are recorded SQL results on three tiny histories I constructed after finding the error.</p>{queries}
<h2>Even a test can miss a bug</h2>
<p>The short query passed our chosen ten-row example. It failed on larger logs. So I replayed the same 32 requests, changing which small example had to agree before we trusted a short query. With two examples it had to pass both. A failure triggered the longer answer from original Glimmer.</p>
<p>How often did the strategy meet every comparison target?</p>{bars}
<p>Each bar counts example choices. All reuse the same predictions. The targets require at least as many correct answers and complete pairs as always going long, no more runnable errors, fewer generated tokens and more correct answers than expected from random retries of the same count.</p>
<p>This follow-up tests sensitivity after seeing the scores. Checking a second example also requires another trusted result. Token counts omit that work.</p></main></html>"""


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(render(Path(__file__).parent / "results"))
