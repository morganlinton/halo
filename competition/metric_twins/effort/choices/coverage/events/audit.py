"""Replay predictions, check coverage independently and apply the frozen comparison."""

import json
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path

from ..verify import require
from .build import prepare, records
from .score import decide, read, report, threshold

SEEDS = (41, 42, 43)


def beats(candidate, control):
    a = [len(v["exact"]) for v in candidate]
    b = [len(v["exact"]) for v in control]
    return (
        sum(a) > sum(b)
        and sum(x > y for x, y in zip(a, b, strict=True)) >= 2
        and sum(v["false_complete"] for v in candidate) < sum(v["false_complete"] for v in control)
    )


def advance(scores):
    candidate = [scores[f"event-{s}"]["event"] for s in SEEDS]
    controls = [[scores["base"]["event"]] * 3] + [
        [scores[f"direct-{s}"][mode] for s in SEEDS] for mode in ("direct", "calibrated")
    ]
    return all(beats(candidate, c) for c in controls)


def check_sql(pred, mode, v):
    t = threshold(pred)
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("create table evidence(domain,question,id,gold,chosen)")
        for r in records("test"):
            keep, _ = decide(r, pred, mode, t)
            ids = set(r["ids"])
            db.executemany(
                "insert into evidence values (?,?,?,?,?)",
                [
                    (r["domain"], r["id"][:-2], i, i in ids and bool(r["code"] & r["target"]), i in ids and keep)
                    for i in r["roster"]
                ],
            )
        rows = db.execute("""select domain,question,min(g),min(c) from
          (select domain,question,id,max(gold) g,max(chosen) c from evidence group by domain,question,id)
          group by domain,question""").fetchall()
        require(len(rows) == 48 and sum(g for _, _, g, _ in rows) == 24, "rosters")
        failed = {d for d, _, g, c in rows if g != c}
        require(sorted({r[0] for r in rows} - failed) == v["decisions"], "decisions")
        require(sum(c > g for _, _, g, c in rows) == v["false_complete"], "false complete")
        require(sum(g > c for _, _, g, c in rows) == v["false_missing"], "false missing")


def tables(root):
    with tempfile.TemporaryDirectory() as tmp:
        require(
            prepare(Path(tmp) / "data") == json.loads(Path(__file__).with_name("frozen.json").read_text()),
            "input hashes",
        )
    scores = report(root)
    lines = [
        "# All comparisons",
        "",
        "The event method "
        + ("passed" if advance(scores) else "did not pass")
        + " the [advance rule](../README.md) frozen at 31722087.",
        "",
        "Exact counts workflows with all sixteen field decisions correct. Coverage counts workflows with all four complete or missing decisions correct. False complete and false missing each have 24 opportunities. Fields counts correct inclusion decisions. Named counts correct event labels. The calibrated cutoff uses development data only.",
        "",
        "| Weights | Prompt or cutoff | Exact /12 | Coverage /12 | False complete | False missing | Fields /192 | Named /192 | Cutoff |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    budgets = []
    for name, modes in scores.items():
        pred = read(root / f"{name}.jsonl")
        if name != "base":
            state = json.loads((root / name / "trainer_state.json").read_text())
            require(state["global_step"] == 8, name)
            require(len(bytes.fromhex((root / name / "adapter.sha256").read_text().split()[0])) == 32, name)
            last = state["log_history"][-1]
            budgets.append(
                f"| {name} | {int(last['num_attended_tokens_seen'])} | {last['num_unmasked_output_tokens_seen']} |"
            )
        for mode, v in modes.items():
            check_sql(pred, mode, v)
            cells = [
                name,
                mode,
                len(v["exact"]),
                len(v["decisions"]),
                v["false_complete"],
                v["false_missing"],
                v["fields"],
                v["named"],
                v["threshold"],
            ]
            lines.append("| " + " | ".join("—" if x is None else str(x) for x in cells) + " |")
    lines += [
        "",
        "## Halo training budgets",
        "",
        "| Run | Attended tokens | Supervised tokens |",
        "|---|---:|---:|",
        *budgets,
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.stdout.write(tables(Path(sys.argv[1])))
