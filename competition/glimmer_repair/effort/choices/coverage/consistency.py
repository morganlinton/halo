"""Count the same pairs solved across training seeds and prompt conditions."""

import json
import sys
from pathlib import Path

from . import switch
from .build import SEEDS, corpus
from .score import assess, read


def ceiling(rows, predictions):
    possible = {}
    for row in rows:
        flags = assess(row, "sources", predictions[row["id"]])
        pair = row["id"].split("/")[0]
        possible[pair] = possible.get(pair, True) and (flags["invalid"] or flags["decision"])
    return sum(possible.values())


def passed(runs, arm, metric):
    names = [arm] if arm.startswith("base-") else [f"{arm}-{seed}" for seed in SEEDS]
    return set.intersection(*(set(runs[name]["pairs"][metric]["passed"]) for name in names))


def table(root):
    lines = [
        "# Which pairs survive every run?",
        "",
        "We added this check after the first study. Each cell counts distinct pairs. "
        "Every trained seed must solve the same pair in both presentations. Original Glimmer ran once per prompt. "
        "Both requires success with and without worked examples. Exact requires the right sources throughout both prompts.",
    ]
    for title, plain, examples in [
        ("Record changes out of 36", "primary", "examples"),
        ("Question changes out of 16", "switch", "switch-examples"),
    ]:
        groups = [json.loads((root / folder / "scores.json").read_text()) for folder in (plain, examples)]
        lines.extend(
            ["", "## " + title, "", "| Method | Plain | Examples | Both | Exact |", "|---|---:|---:|---:|---:|"]
        )
        for arm in (
            "base-direct",
            "base-witness",
            "base-sources",
            "direct",
            "witness",
            "sources",
            "paired",
            "shuffled",
        ):
            a, b = [passed(g, arm, "decision") for g in groups]
            exact = (
                "—"
                if arm.endswith(("direct", "witness"))
                else len(set.intersection(*(passed(g, arm, "exact_sources") for g in groups)))
            )
            lines.append(f"| {arm} | {len(a)} | {len(b)} | {len(a & b)} | {exact} |")
        rows = switch.records() if plain == "switch" else corpus(True)
        limits = [ceiling(rows, read(root / folder / "base-sources.jsonl")) for folder in (plain, examples)]
        lines.extend(
            [
                "",
                f"How much could invalid formatting explain? Even granting original Glimmer every invalid "
                f"source answer while keeping its valid answers fixed, it could solve at most {limits[0]} pairs "
                f"without examples and {limits[1]} with them. These are hypothetical bounds. A different prompt "
                "could also change valid answers.",
            ]
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.stdout.write(table(Path(__file__).parent / "results"))
