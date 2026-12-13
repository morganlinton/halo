"""Build a self-contained review of the recorded regression-test predictions."""

import sys
from html import escape
from pathlib import Path

from .catch import CASES, development
from .report import binary
from .score import read

WHY = {
    "default limit": "Zero is a valid limit. Returning the default of 20 still satisfies an upper bound of 20.",
    "filter archived": "The old code returns [3]. The patch returns [0, 3]. Both sum to three. Counting the surviving entries exposes the missing zero.",
    "page count": "Eight items fill two pages exactly. Five need a partially filled second page, where rounding down fails.",
    "stable order": "Sorting the result in the test erases the ordering mistake.",
    "copy on update": "A shallow copy has a new outer dictionary but shares the inner list. Inspecting the original after mutation exposes the alias.",
    "route prefix": "The old function strips any leading character from the set /api. It eats the first i in items but leaves users alone.",
    "round charges": "Python rounds an exact halfway tie to the nearest even integer. Both versions round 5.5 to six. They disagree on 4.5.",
    "case insensitive": "Both versions lowercase the capital M. Only case folding equates the German sharp s with ss here.",
    "cache key": "A repeat of the same input cannot expose a collision between different orders.",
    "retry ceiling": "The end of range is exclusive. Only the longer range reaches four.",
    "escaped dot": "The old pattern accepts any single character where the literal dot belongs. Both versions accept the intended spelling.",
    "keep blanks": "Filtering empty strings discards the evidence of the extra space.",
}


def build(path):
    tasks = development()
    rows = read(path)
    stats = {m: binary(tasks, rows, m) for m in ("direct", "free")}
    replies = {r["id"]: r["output"].strip() for r in rows}
    sections = []
    for name, old, new, good, weak in sorted(CASES, key=lambda x: x[0] != "filter archived"):
        tests = ""
        for test, label in [(weak, "MISSED"), (good, "CAUGHT")]:
            (task,) = [t for t in tasks if t["group"] == name and t["label"] == label]
            answers = [escape(replies[m + "/" + task["id"]]) for m in ("direct", "free")]
            result = "Passed" if label == "MISSED" else "Failed"
            tests += f"""<section><pre>{escape(test)}</pre><details><summary>Would this test catch the bug?</summary>
            <p>Before the fix <b>{result}</b> · After the fix <b>Passed</b></p>
            <p>Actual verdict <strong>{label}</strong></p><p>Immediate reply <b>{answers[0]}</b><br>Room to reason <b>{answers[1]}</b></p></details></section>"""
        sections.append(f"""<article><h2>{escape(name.capitalize())}</h2><small>Before</small><pre>def f(x): return {escape(old)}</pre>
        <small>After</small><pre>def f(x): return {escape(new)}</pre>{tests}<details><summary>Why the tests disagree</summary><p>{escape(WHY[name])}</p></details></article>""")
    summary = "".join(
        f"<p>{title} · {s['correct']}/24 correct · {s['false_approval']}/12 weak tests endorsed · {s['tokens']:,} generated tokens</p>"
        for title, s in [("Immediate", stats["direct"]), ("Room to reason", stats["free"])]
    )
    return (
        """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Would the test catch the bug? · Morgan Linton</title>
<style>body{margin:3em auto;padding:0 5%;max-width:780px;background:#f6f4ee;color:#143640;font:18px/1.55 system-ui}
h1,h2{font:normal clamp(34px,6vw,58px)/1.06 Georgia}h2{font-size:32px;margin:0 0 15px}
article{background:white;border:1px solid #cbd8d8;border-radius:16px;padding:24px;margin:28px 0}
small{font-weight:bold;text-transform:uppercase;letter-spacing:.08em}pre{font-size:16px;white-space:pre-wrap;overflow-wrap:anywhere}
section{background:#103844;color:white;border-radius:9px;padding:14px;margin:14px 0}summary{cursor:pointer;text-decoration:underline;text-underline-offset:4px}strong{color:#ffc683}summary:focus-visible{outline:3px solid #d97932}</style>
<main><small>Morgan Linton · Halo · Private development study</small><h1>Both tests passed. Which one would have caught the bug?</h1>
<p>A coding agent says its new test would have failed before the fix. I ran each test against both versions in Python. CAUGHT means it failed before and passed after. MISSED means it passed both times.</p>
<p>Try the first pair. The bug silently drops zeroes. Open each test to compare its actual result with two replies from original Muse Glimmer.</p>"""
        + sections[0]
        + "<h2>Across all twelve repairs</h2>"
        + summary
        + """<p>These are two ways of asking the same untrained base model for a verdict. Both have a 4,096-token ceiling. I chose the opening example after scoring. These small, hand-written cases do not estimate a production error rate. No trained adapter was evaluated in this diagnostic.</p>"""
        + "".join(sections[1:])
        + "</main></html>"
    )


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(build(Path(__file__).parent / "results/catch.jsonl"))
