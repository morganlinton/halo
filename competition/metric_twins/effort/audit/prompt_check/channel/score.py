"""Replay both output modes against the original fixed numerical checks."""

import json
import sys
from pathlib import Path

from ..design import requests
from ..score import sql


def prompts():
    return [{"id": r["id"][4:], "messages": r["messages"]} for r in requests() if r["id"].startswith("sql/")]


def run(folder):
    if (folder / "weights.txt").read_text().strip() != sql.SHA:
        raise ValueError("Unexpected adapter")
    inputs = prompts()
    expected = [m + "/" + r["id"] for m in ("free", "direct") for r in inputs]
    rows = {m: sql.load(folder / (m + ".jsonl")) for m in ("base", "selected")}
    if any([r["id"] for r in v] != expected for v in rows.values()):
        raise ValueError("Incomplete predictions")
    out = {}
    for mode in ("free", "direct"):
        runs = {k: [r for r in v if r["id"].startswith(mode + "/")] for k, v in rows.items()}
        report = sql.evaluate_outputs(
            {k: [{"id": r["id"].split("/", 1)[1], "output": r["output"]} for r in v] for k, v in runs.items()}
        )
        for k, v in runs.items():
            report["models"][k]["generation"] = {
                key: sum(r[key] for r in v) for key in ("tokens", "internal_turn", "found", "capped")
            }
        out[mode] = report
    return out


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2) + "\n")
