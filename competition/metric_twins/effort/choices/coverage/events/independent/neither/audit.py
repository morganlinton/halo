"""Replay the frozen comparison and resample whole workflows across paired seeds."""

import json
import random
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from ....verify import require
from ...score import decide
from ..audit import check_sql
from ..score import SEEDS, load
from .build import HERE, prepare, rows
from .score import report


def passes(new, control):
    pairs = list(zip(new, control, strict=True))
    return (
        sum(a["false_complete"] < b["false_complete"] for a, b in pairs) >= 2
        and sum(a["false_complete"] - b["false_complete"] for a, b in pairs) < 0
        and all(sum(len(a[k]) - len(b[k]) for a, b in pairs) >= 0 for k in ("exact", "decisions"))
        and sum(a[k] - b[k] for a, b in pairs for k in ("false_complete", "false_missing")) < 0
    )


def errors(path, data):
    pred = load(path, data)
    groups = defaultdict(list)
    for r in data:
        groups[r["id"].rsplit("/", 1)[0]].append(r)
    counts = defaultdict(Counter)
    for group in groups.values():
        gold = set(group[0]["roster"])
        guess = gold.copy()
        for r in group:
            if r["code"] & r["target"]:
                gold.difference_update(r["ids"])
            if decide(r, pred, "event", 0)[0]:
                guess.difference_update(r["ids"])
        c = counts[group[0]["domain"]]
        c["false_complete"] += bool(gold) and not guess
        c["false_missing"] += bool(guess) and not gold
    return counts


def interval(delta):
    rng = random.Random(65489)
    draws = sorted(sum(rng.choices(delta, k=len(delta))) for _ in range(10000))
    return f"{sum(delta):+.2f} ({draws[249]:+.2f} to {draws[9749]:+.2f})"


def tables(root):
    with tempfile.TemporaryDirectory() as tmp:
        require(prepare(Path(tmp) / "inputs") == json.loads((HERE / "frozen.json").read_text()), "inputs")
    data = list(rows())
    scores = report(root)
    by_case = {}
    budgets = []
    lines = [
        "# All results",
        "",
        "Every model saw the same 384 prompts. Exact counts workflows with every label right in both orders. Coverage counts workflows with every complete or missing decision right. Correct rejections count irrelevant fields labeled neither. Useful rejections count relevant fields incorrectly labeled neither. Each error column is a count, so lower is better for useful rejections and both false report columns.",
        "",
        "| Run | Exact /48 | Coverage /48 | Labels /384 | Correct rejections /96 | Useful rejections /288 | False complete /96 | False missing /96 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, v in scores.items():
        path = root / f"{name}.jsonl"
        check_sql(path, v, data)
        by_case[name] = errors(path, data)
        for k in ("false_complete", "false_missing"):
            require(sum(c[k] for c in by_case[name].values()) == v[k], name)
        cells = [
            name,
            len(v["exact"]),
            len(v["decisions"]),
            v["named"],
            v["rejected"],
            v["useful_rejected"],
            v["false_complete"],
            v["false_missing"],
        ]
        lines.append("| " + " | ".join(map(str, cells)) + " |")
        if name != "base":
            old = name.startswith("previous")
            folder = HERE.parent / "results" / name.replace("previous", "reversed") if old else root / name
            state = json.loads((folder / "trainer_state.json").read_text())
            require(state["global_step"] == (8 if old else 16), name)
            require(len(bytes.fromhex((folder / "adapter.sha256").read_text().split()[0])) == 32, name)
            last = state["log_history"][-1]
            budgets.append(
                f"| {name} | {int(last['num_attended_tokens_seen'])} | {last['num_unmasked_output_tokens_seen']} |"
            )
    lines += [
        "",
        "## Extra neither practice minus each control",
        "",
        "Negative changes in errors favor extra practice. Positive changes in exact workflows favor extra practice. Each cell shows the mean count difference and a descriptive 95% interval from 10,000 resamples of 48 workflows. Each draw keeps both orders, both questions and all seeds together. The interval describes this quiz mix and does not capture variation from retraining. Original Glimmer ran once. The previous models used fewer updates.",
        "",
        "| Control | False complete /96 | False missing /96 | Exact /48 | Rule |",
        "|---|---:|---:|---:|---|",
    ]
    for arm in ("balanced", "base", "previous"):
        pairs = [(f"neither-{s}", "base" if arm == "base" else f"{arm}-{s}") for s in SEEDS]
        passed = passes([scores[a] for a, _ in pairs], [scores[b] for _, b in pairs])
        cells = [arm]
        for k in ("false_complete", "false_missing", "exact"):

            def value(n, d, metric=k):
                return int(d in scores[n]["exact"]) if metric == "exact" else by_case[n][d][metric]

            cells.append(
                interval(
                    [sum(value(a, d) - value(b, d) for a, b in pairs) / len(pairs) for d in sorted(by_case["base"])]
                )
            )
        cells.append("context only" if arm == "previous" else "pass" if passed else "fail")
        lines.append("| " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Training budgets",
        "",
        "| Run | Attended tokens | Supervised tokens |",
        "|---|---:|---:|",
        *budgets,
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.stdout.write(tables(Path(sys.argv[1])))
