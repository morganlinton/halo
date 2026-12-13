"""Display all fixed policies. Prefer more verified and fewer wrong finishes at fixed attempts."""

import json
import sys

from .world import ROOT, SEEDS

LABELS = {
    "retry": "Retry",
    "one_reverse_veto": "Reverse",
    "forward_consensus_against_veto": "Disagreement",
    "forward_or_one_reverse": "Reverse + disagreement",
    "either": "Either",
    "either_one_reverse_veto": "Reverse + either",
    "both": "Both",
    "positive_margin": "More forward than reverse matches",
    "directional_vote": "One directional vote",
    "two_directional_votes": "Two directional votes",
    "either_reverse_consensus": "Either + reverse consensus on alternative",
    "both_reverse_veto": "Two reverse matches veto",
    "combined_veto": "Two reverse matches or disagreement veto",
    "forward_plus_one_reverse": "Disagreement and one reverse match required to veto",
    "forward_plus_both_reverse": "Disagreement and two reverse matches required to veto",
    "guided_collision_veto": "Guided reverse veto",
    "any_reverse_veto": "Any reverse veto including guided",
    "either_guided_veto": "Either + guided reverse veto",
    "either_both_reverse_veto": "Either + two reverse matches veto",
    "either_any_veto": "Either + any reverse veto including guided",
}
FIELDS = ("verified", "wrong", "withheld_or_timeout")


def pool(writers):
    if set(writers) != set(map(str, SEEDS)) or any(set(rows) != set(LABELS) for rows in writers.values()):
        raise ValueError("Incomplete writer or policy coverage")
    return {name: {k: sum(rows[name][k] for rows in writers.values()) for k in FIELDS} for name in LABELS}


def dominates(a, b):
    return (
        a["verified"] >= b["verified"]
        and a["wrong"] <= b["wrong"]
        and (a["verified"] > b["verified"] or a["wrong"] < b["wrong"])
    )


def cell(rows, name):
    point = rows[name]
    text = "/".join(str(point[k]) for k in FIELDS)
    return text if any(dominates(r, point) for r in rows.values()) else f"**{text}**"


def table():
    writers = json.loads((ROOT / "results/opposite-check.json").read_text())["final"]
    transfer = json.loads((ROOT / "results/veto-transfer.json").read_text())
    transfer["retry"] = transfer.pop("scripted")
    columns = [*(writers[str(s)] for s in SEEDS), pool(writers), transfer]
    lines = ["| Rule | 503 | 547 | 593 | Pooled | Separate scripted test |", "| --- | --- | --- | --- | --- | --- |"]
    for name, label in LABELS.items():
        lines.append("| " + " | ".join([label, *(cell(rows, name) for rows in columns)]) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    sys.stdout.write(table() + "\n")
