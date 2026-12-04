"""Independent SQL replay and paired workflow comparisons."""

import json
import random
import sqlite3
import sys
import tempfile
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path

from ...verify import require
from ..audit import beats
from ..score import decide
from .build import HERE, domains, prepare, rows
from .score import ARMS, SEEDS, load, report


def check_sql(path, v, data=None):
    if data is None:
        data = list(rows())
    pred = load(path, data)
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("create table log(workflow,question,item,expected,selected)")
        for r in data:
            keep, _ = decide(r, pred, "event", 0)
            db.executemany(
                "insert into log values (?,?,?,?,?)",
                [
                    (
                        r["domain"],
                        r["id"].rsplit("/", 1)[0],
                        i,
                        i in r["ids"] and bool(r["code"] & r["target"]),
                        i in r["ids"] and keep,
                    )
                    for i in r["roster"]
                ],
            )
        groups = db.execute("""select workflow,question,min(g),min(p),min(exact) from
            (select workflow,question,item,max(expected) g,max(selected) p,min(expected=selected) exact
             from log group by workflow,question,item)
             group by workflow,question""").fetchall()
    require(len(groups) == 192 and sum(g for _, _, g, _, _ in groups) == 96, "balance")
    require(sum(p > g for _, _, g, p, _ in groups) == v["false_complete"], "false complete")
    require(sum(p < g for _, _, g, p, _ in groups) == v["false_missing"], "false missing")
    names = {r["domain"] for r in data}
    require(sorted(names - {d for d, _, g, p, _ in groups if g != p}) == v["decisions"], "coverage")
    require(sorted(names - {d for d, _, _, _, ok in groups if not ok}) == v["exact"], "exact")


def advance(v, base):
    return beats(v, [base] * len(v)) and sum(len(x["decisions"]) for x in v) >= len(v) * len(base["decisions"])


def interval(candidate, base):
    delta = [sum(d[0] in x["exact"] for x in candidate) / len(candidate) - (d[0] in base["exact"]) for d in domains()]
    rng = random.Random(1073)
    samples = sorted(sum(rng.choices(delta, k=len(delta))) for _ in range(10000))
    return sum(delta), samples[249], samples[9749]


def breakdown(path):
    data = list(rows())
    pred = load(path, data)
    # Group by workflow and field, then compare correctness under the two orders.
    groups = {}
    for r in data:
        _, domain, view, side, field = r["id"].split("/")
        if side == "1":
            groups.setdefault((domain, field), {})[view] = decide(r, pred, "event", 0)[1] == r["code"]
    counts = [0, 0, 0]
    for pair in groups.values():
        counts[sum(pair.values())] += 1
    return counts


def errors(path):
    data = list(rows())
    pred = load(path, data)
    groups = defaultdict(list)
    counts = Counter()
    for r in data:
        keep, code = decide(r, pred, "event", 0)
        if r["id"].split("/")[3] == "1" and code == r["code"]:
            counts["correct" + str(code)] += 1
        groups[r["id"].rsplit("/", 1)[0]].append((r, keep))
    for group in groups.values():
        gold = set(group[0][0]["roster"])
        guess = gold.copy()
        for r, keep in group:
            if r["code"] & r["target"]:
                gold.difference_update(r["ids"])
            if keep:
                guess.difference_update(r["ids"])
        if gold and not guess:
            sources = {
                ("other" if r["code"] else "neither") for r, keep in group if keep and gold.intersection(r["ids"])
            }
            counts["mixed" if len(sources) > 1 else next(iter(sources))] += 1
    return counts


def tables(root):
    with tempfile.TemporaryDirectory() as tmp:
        require(prepare(Path(tmp) / "input") == json.loads((HERE / "frozen.json").read_text()), "inputs")
    scores = report(root)
    base = scores["base"]
    lines = [
        "# All runs on 48 workflows",
        "",
        "Every model saw the same hidden prompts. Visible means the earlier adapters saw the requested goal during training only. Hidden removes that goal. Reversed also swaps the event order in the second copy of each practice example.",
        "",
        "Exact requires all labels under both orders. Coverage requires all four roster decisions. Extra and lost count exact workflows gained and lost against original Glimmer. False complete and false missing each have 96 opportunities. Swaps counts fields whose predicted meaning changed when we reversed the candidate order. Lower is better for the last three columns.",
        "",
        "| Model | Exact /48 | Extra | Lost | Coverage /48 | Labels /384 | False complete | False missing | Swaps /192 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    budgets = []
    for name, v in scores.items():
        check_sql(root / f"{name}.jsonl", v)
        a, b = set(v["exact"]), set(base["exact"])
        vals = [
            name,
            len(a),
            len(a - b),
            len(b - a),
            len(v["decisions"]),
            v["named"],
            v["false_complete"],
            v["false_missing"],
            v["order_disagreements"],
        ]
        lines.append("| " + " | ".join(map(str, vals)) + " |")
        if name != "base":
            folder = (
                HERE.parent / "results" / name.replace("visible", "event")
                if name.startswith("visible")
                else root / name
            )
            state = json.loads((folder / "trainer_state.json").read_text())
            require(
                state["global_step"] == 8
                and len(bytes.fromhex((folder / "adapter.sha256").read_text().split()[0])) == 32,
                name,
            )
            last = state["log_history"][-1]
            budgets.append(
                f"| {name} | {int(last['num_attended_tokens_seen'])} | {last['num_unmasked_output_tokens_seen']} |"
            )

    lines += [
        "",
        "## Paired differences",
        "",
        "We resampled 48 whole workflows with replacement 10,000 times, keeping all seeds and both orders together. The interval spans the empirical 2.5th and 97.5th percentiles of the mean change in exact workflows out of 48. It describes sensitivity to this quiz mix. It does not account for new training seeds or establish performance on real logs. Shared counts the same exact workflows solved in all three seeds.",
        "",
        "| Training | Mean change | Interval | Shared | Advance rule |",
        "|---|---:|---|---:|---|",
    ]
    for arm in ARMS:
        v = [scores[f"{arm}-{s}"] for s in SEEDS]
        avg, low, high = interval(v, base)
        common = set.intersection(*(set(x["exact"]) for x in v))
        verdict = "control" if arm == "visible" else ("pass" if advance(v, base) else "fail")
        lines.append(f"| {arm} | {avg:+.2f} | {low:+.2f} to {high:+.2f} | {len(common)} | {verdict} |")
    lines += [
        "",
        "## Correct under both orders",
        "",
        "After the original baseline, we counted fields classified correctly in both orders, one order or neither. A stable answer can still be wrong. Each row covers 192 fields.",
        "",
        "| Model | Both | One | Neither |",
        "|---|---:|---:|---:|",
    ]
    for name in scores:
        neither, one, both = breakdown(root / f"{name}.jsonl")
        lines.append(f"| {name} | {both} | {one} | {neither} |")
    lines += [
        "",
        "## Which fields hide missing evidence?",
        "",
        "After seeing two seeds, we separated errors by field type. The first three columns count correct labels. The last three partition false complete reports by which incorrectly accepted sources supplied missing IDs. Other measures only the other event. Neither measures neither event. Mixed means both types contributed. In this generator an unrelated field covers the whole roster, so accepting it is especially costly. Real logs may have different coverage.",
        "",
        "| Model | Single event /256 | Both /64 | Neither /64 | Other only | Neither only | Mixed |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, v in scores.items():
        c = errors(root / f"{name}.jsonl")
        require(c["other"] + c["neither"] + c["mixed"] == v["false_complete"], name)
        require(sum(c["correct" + str(i)] for i in range(4)) == v["named"], name)
        lines.append(
            f"| {name} | {c['correct1'] + c['correct2']} | {c['correct3']} | {c['correct0']} | {c['other']} | {c['neither']} | {c['mixed']} |"
        )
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
