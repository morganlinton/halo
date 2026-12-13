"""Frozen transfer probe for three small regression fixtures."""

import json
import random
import re
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

from ... import reserved
from ..quiz import DDL, cases

HERE = Path(__file__).parent
ARMS = ["base", *(f"{arm}-{seed}" for seed in (41, 42, 43) for arm in ("vanilla", "paired"))]
NAMES = {
    "calls": "executions",
    "ticket": "issue_id",
    "position": "attempt_no",
    "asked": "chosen_engine",
    "served": "runtime_engine",
    "depth": "effort_used",
    "green": "tests_ok",
    "signed": "accepted",
    "cents": "charge",
    "labels": "issue_tags",
    "tag": "category",
}
QUESTIONS = {
    "routing": (
        "Count invocations that selected Cedar before routing.",
        "Count invocations that used Cedar after routing.",
    ),
    "retry": (
        "For how many issues did the initial execution pass tests?",
        "For how many issues did at least one execution pass tests?",
    ),
    "review": (
        "Count issues with a successful test suite at some point.",
        "Count issues with a reviewer acceptance at some point.",
    ),
    "alignment": (
        "Count issues where an accepted execution itself passed tests.",
        "Count issues with a test pass and an acceptance, allowing different executions.",
    ),
    "rate": ("What share of executions passed the suite?", "What share of issues had a passing execution?"),
    "spend": (
        "Divide the bill for every execution by the number of distinct issues ever accepted.",
        "Divide the bill for accepted executions alone by the number of distinct issues ever accepted.",
    ),
    "depth": ("How many issues started at high effort?", "How many issues used high effort at least once?"),
    "labels": (
        "How many issues carry the bug category?",
        "How many executions belong to issues carrying the bug category?",
    ),
    "snapshot": (
        "Count issues whose opening execution passed tests.",
        "Count issues whose most recent execution passed tests.",
    ),
    "billing": (
        "Add up charges for individual executions that failed tests.",
        "Add up charges for all executions on issues with no test pass.",
    ),
}
RULES = """Write one read-only SQLite query. Return SQL only, one scalar over the whole log.
Each issue has one or more executions numbered from 1. Retries may follow success.
chosen_engine records the request and runtime_engine records what ran. effort_used is high or low.
tests_ok and reviewer acceptance (accepted) are independent 0/1 flags. Categories apply to the whole issue.
Charges are cents. Return shares as fractions. Round ratios to four decimals, return NULL for an empty
denominator and zero for empty totals."""


def rename(sql):
    return re.sub(r"\b\w+\b", lambda m: NAMES.get(m[0], m[0]), sql)


def prompts():
    return [
        {"id": f"{key}-{i}", "messages": [{"role": "user", "content": "\n".join([RULES, rename(DDL), q])}]}
        for key, pair in QUESTIONS.items()
        for i, q in enumerate(pair)
    ]


def truth_inputs():
    rng = random.Random("independent-routing-v1")
    for i in range(48):
        rows = []
        labels = []
        for j in range(1 + i % 7):
            issue = f"I{j + 10}"
            for tag in ("bug", "urgent", "feature"):
                if rng.randrange(2):
                    labels.append((issue, tag))
            for step in range(1, rng.randint(1, 5) + 1):
                rows.append(
                    (
                        issue,
                        step,
                        rng.choice(["Cedar", "Pine"]),
                        rng.choice(["Cedar", "Pine"]),
                        rng.choice(["high", "low"]),
                        1 if i % 12 == 0 else rng.randrange(2),
                        0 if i % 11 == 0 else rng.randrange(2),
                        rng.randint(1, 100),
                    )
                )
        yield rows, labels


def fixture(path, rows, labels):
    expected = {}
    with closing(sqlite3.connect(path)) as db:
        db.executescript(rename(DDL))
        db.executemany("INSERT INTO executions VALUES(?,?,?,?,?,?,?,?)", rows)
        db.executemany("INSERT INTO issue_tags VALUES(?,?)", labels)
        db.commit()
        for item in cases(rows, {k for k, v in labels if v == "bug"}):
            result = db.execute(rename(item["sql"])).fetchall()
            if result != [(item["expected"],)]:
                raise ValueError((path, item, result))
            expected[item["id"]] = {"columns": 1, "rows": [[item["expected"]]]}
    return expected


def infer(output, adapters):
    reserved.verify(adapters)
    output.mkdir(parents=True)
    source = output / "prompts.jsonl"
    source.write_text("".join(json.dumps(row) + "\n" for row in prompts()))
    for arm in ARMS:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "competition.glimmer_repair.muse.predict",
                str(source),
                str(output / (arm + ".jsonl")),
                "--seed",
                "41",
                *(["--adapter", str(adapters / arm)] if arm != "base" else []),
            ],
            check=True,
        )


if __name__ == "__main__":
    infer(Path(sys.argv[1]), Path(sys.argv[2]))
