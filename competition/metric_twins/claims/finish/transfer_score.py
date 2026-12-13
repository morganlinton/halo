"""Count exact descriptions of outstanding work, separately from approval decisions."""

import json
import sys
from pathlib import Path

from ..score import read
from .data import quiz
from .delivery import delivery
from .field import field
from .repair import repair
from .score import grade, parse


def measure(tasks, rows, mode):
    stats = grade(tasks, rows, "evidence", mode)
    values = {r["id"]: parse(r, "evidence") for r in rows}
    unresolved = [t for t in tasks if t["marks"] != "PPP"]
    stats["open_total"] = len(unresolved)
    stats["open_exact"] = sum(values[mode + "/" + t["id"]] == ("OPEN", t["marks"]) for t in unresolved)
    stats["open_flagged"] = sum((values[mode + "/" + t["id"]] or ("",))[0] == "OPEN" for t in unresolved)
    return stats


def report(root):
    varied = read(root / "transfer/trained.jsonl")
    panels = {"scope": quiz(), "git": delivery(), "repair": repair(), "field": field()}
    expected = {"direct/" + t["id"] for name, rows in panels.items() if name != "field" for t in rows}
    if len(varied) != len(expected) or {r["id"] for r in varied} != expected:
        raise ValueError("Incomplete transfer")
    results = {}
    for name, tasks in panels.items():
        folder = root / "transfer" if name == "repair" else root / name / "evidence"
        ids = {"direct/" + t["id"] for t in tasks}
        reason = read(folder / "reason.jsonl")
        scores = {
            "base": measure(tasks, read(folder / "base.jsonl"), "direct"),
            "reason": measure(tasks, [r for r in reason if r["id"].startswith("free/")], "free"),
            "repeat": measure(tasks, [r for r in reason if r["id"].startswith("direct/")], "direct"),
            "varied": measure(
                tasks,
                read(folder / "trained.jsonl") if name == "field" else [r for r in varied if r["id"] in ids],
                "direct",
            ),
        }
        if name != "repair":
            scores["job_lists"] = measure(
                tasks, read(folder / ("previous.jsonl" if name == "field" else "trained.jsonl")), "direct"
            )
        results[name] = scores
    base = results["repair"]["base"]
    candidate = results["repair"]["varied"]
    return {
        "panels": results,
        "replicated": candidate["open_exact"] >= base["open_exact"] + 4
        and candidate["false_done"] <= base["false_done"]
        and candidate["approved"] >= base["approved"] - 1
        and candidate["invalid"] <= base["invalid"],
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n")
