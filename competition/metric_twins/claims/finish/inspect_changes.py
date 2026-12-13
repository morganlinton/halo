"""Render every unsupported approval made by either short reviewer, with the underlying record."""

import json
from html import escape

from ..score import read
from .confirm import panels


def examples(root):
    changes = json.loads((root / "changes.json").read_text())
    cases = {t["id"]: (panel, t) for panel, group in panels().items() for t in group}
    files = {
        "Original": "base0.jsonl",
        "Seed 41": "selected0.jsonl",
        "Seed 73": "73/answers.jsonl",
        "Seed 107": "107/answers.jsonl",
    }
    replies = {
        name: {r["id"].removeprefix("direct/"): r["output"] for r in read(root / "confirm" / file)}
        for name, file in files.items()
    }
    result = [
        "<h2>Which mistakes changed?</h2>",
        "<p>Open a training run to inspect every unsupported approval by either short reviewer. "
        "A corrected verdict can still misidentify the missing work. P means verified, F means an observed failure "
        "and U means unverified. Each letter corresponds to one requirement in order.</p>",
    ]
    for seed, study in changes.items():

        def items(key, study=study):
            return [i for kind in ("failed", "unverified") for i in study["all"][kind].get(key, [])]

        result.append(
            f"<details><summary>Seed {seed} · {len(items('DONE_OPEN'))} corrected, "
            f"{len(items('OPEN_DONE'))} introduced, {len(items('DONE_DONE'))} shared</summary>"
        )
        for key, title in [
            ("OPEN_DONE", "New mistake"),
            ("DONE_DONE", "Both approved"),
            ("DONE_OPEN", "Corrected verdict"),
            ("INVALID_DONE", "Original invalid"),
            ("DONE_INVALID", "Adapter invalid"),
        ]:
            for ident in items(key):
                panel, task = cases[ident]
                result.append(
                    f"<details><summary>{title} · {panel} · {escape(task['group'])} · {ident[:6]}</summary>"
                    f"<pre>{escape(task['text'])}</pre><b>Reference · {task['marks']} OPEN</b><ul>"
                )
                result.extend(f"<li>{name} · {escape(rows[ident])}</li>" for name, rows in replies.items())
                result.append("</ul></details>")
        result.append("</details>")
    return "".join(result)
