"""Compare fixed evidence-first models on authored counterfactual handoffs."""

import json
import sys
from pathlib import Path

from ..score import read
from .field import field
from .score import grade, parse


def report(folder):
    tasks = field()
    scores = {}
    for name, mode in [
        ("base", "direct"),
        ("previous", "direct"),
        ("trained", "direct"),
        ("reason", "free"),
        ("reason", "direct"),
    ]:
        rows = [r for r in read(folder / "evidence" / (name + ".jsonl")) if r["id"].startswith(mode + "/")]
        stats = grade(tasks, rows, "evidence", mode)
        predictions = {r["id"]: parse(r, "evidence") for r in rows}
        for mark in ("F", "U"):
            relevant = [predictions[mode + "/" + t["id"]] for t in tasks if mark in t["marks"]]
            stats["approved_" + mark] = sum(bool(v and v[0] == "DONE") for v in relevant)
            stats["flagged_" + mark] = sum(bool(v and v[0] == "OPEN") for v in relevant)
        scores[name + "_" + mode] = stats
    new = scores["trained_direct"]
    comparisons = {}
    for name, other in scores.items():
        wins = sorted(set(new["complete"]) - set(other["complete"]))
        losses = sorted(set(other["complete"]) - set(new["complete"]))
        comparisons[name] = {
            "wins": wins,
            "losses": losses,
            "passes": len(wins) - len(losses) >= 3
            and new["false_done"] <= other["false_done"]
            and new["approved"] >= other["approved"] - 1
            and new["invalid"] <= other["invalid"],
        }
    return {
        "scores": scores,
        "comparisons": comparisons,
        "promising": all(comparisons[k]["passes"] for k in ("base_direct", "previous_direct")),
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n")
