"""Descriptive totals across correlated panels. Each request counts once per model."""

import json
import sys
from pathlib import Path


def totals(panels):
    keys = ("requests", "open_total", "open_exact", "false_done", "approved", "invalid", "exact", "tokens")
    counts = {k: sum(p[k] for p in panels.values()) for k in keys}
    counts["supported"] = counts["requests"] - counts["open_total"]
    return counts


def report(root):
    transfer = json.loads((root / "transfer.json").read_text())["panels"]
    confirm = json.loads((root / "confirm/report.json").read_text())["scores"]
    rows = {k: totals({name: p[k] for name, p in transfer.items()}) for k in ("base", "varied", "reason")}
    for name in ("73", "107"):
        rows[name] = totals(confirm[name])
    for i in range(3):
        if totals(confirm["base" + str(i)]) != rows["base"] or totals(confirm["selected" + str(i)]) != rows["varied"]:
            raise ValueError("Confirmation differs. Report the repeats separately.")
    return rows


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n")
