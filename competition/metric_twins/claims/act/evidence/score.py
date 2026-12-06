"""Replay every decision. Hidden grading information never goes into the model prompt."""

import json
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

from .world import LIMIT, TOOLS, parse, sessions


@lru_cache(maxsize=8192)
def python_outputs(files, inputs):
    with tempfile.TemporaryDirectory() as tmp:
        for name, source in files:
            (Path(tmp) / name).write_text(source)
        code = (
            "import json,sys,tools;print(json.dumps([[tools.scan(x),tools.render(x)] for x in json.load(sys.stdin)]))"
        )
        return subprocess.run(
            [sys.executable, "-E", "-s", "-S", "-B", "-c", code],
            cwd=tmp,
            input=json.dumps(inputs),
            capture_output=True,
            text=True,
            check=True,
            timeout=6,
        ).stdout


def confirm(s, inputs):
    got = json.loads(python_outputs(tuple(sorted(s.files().items())), tuple(inputs)))
    if got != [list(s.outputs(x)) for x in inputs]:
        raise ValueError("Exported Python differs from interpreter")


def report(path, independent=False, factory=sessions):
    states = factory()
    blind = path.stem.endswith("-blind")
    rows = {
        k: {
            "tokens": 0,
            "probes": 0,
            "labels": 0,
            "correct_labels": 0,
            "wrong_seen": False,
            "ignored": False,
            "correct_label_ignored": False,
            "invalid": 0,
        }
        for k in states
    }
    for line in path.read_text().splitlines():
        r = json.loads(line)
        k = r["id"]
        s = states[k]
        o = rows[k]
        raw = r["action"]
        label, action = parse(raw)
        o["tokens"] += r["tokens"]
        if s.history and parse(s.history[-1][0])[1] == "PROBE":
            bits = s.bits()
            labelled = label not in ("", "--")
            o["labels"] += int(labelled)
            o["correct_labels"] += int(label == bits)
            if not blind and bits != "00":
                o["wrong_seen"] = True
                o["ignored"] |= action == "DONE"
                o["correct_label_ignored"] |= label == bits and action == "DONE"
        if action == "PROBE":
            o["probes"] += 1
            if independent:
                confirm(s, [s.ticket.probe()])
        if independent and action == "CHECK":
            confirm(s, ["", "UnChanged"])
        s.step(raw)
        if s.history[-1][1] != r["feedback"]:
            raise ValueError("Observation differs")
        o["invalid"] += int(r["feedback"] == "Invalid action")
    for k, s in states.items():
        if not s.done and len(s.history) != LIMIT:
            raise ValueError("Truncated episode")
        if independent:
            confirm(s, [s.ticket.probe(), *s.ticket.private()])
        ok = s.solved()
        rows[k].update(
            solved=ok,
            verified=ok and s.checked and s.done,
            false_done=s.done and not ok,
            unchecked=s.done and not s.checked,
            timeout=not s.done,
            actions=len(s.history),
            unnecessary=any(
                s.code[n] != "x" and s.initially_correct(active) for n, active in zip(TOOLS, s.installed, strict=True)
            ),
        )
    groups = sorted({k.split("-")[0] for k in rows})
    complete = [g for g in groups if all(rows[g + "-" + ab]["verified"] for ab in ("00", "01", "10", "11"))]
    totals = {f: sum(r[f] for r in rows.values()) for f in next(iter(rows.values()))}
    totals.update(
        tasks=len(rows),
        groups=len(groups),
        complete=len(complete),
        preserved=sum(
            r["verified"] for k, r in rows.items() if all(states[k].initially_correct(i) for i in states[k].installed)
        ),
        transfer=sum(r["verified"] for k, r in rows.items() if states[k].ticket.kind == "expand"),
    )
    return {"totals": totals, "complete": complete, "records": rows}
