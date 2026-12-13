"""Practice distinguishing evidence on one event from evidence across a history."""

import random
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from ....generate import dump_rows, export_training
from ....questions import messages

# Each domain supplies a table, grouping key, event, and two independent signals.
TRAIN = [
    ("builds", "revision", "build", "compiled", "packaged"),
    ("deploys", "service", "deployment", "healthy", "promoted"),
    ("scans", "project", "scan", "lint_clean", "types_clean"),
    ("benchmarks", "branch", "trial", "fast", "accurate"),
    ("backups", "host", "backup", "encrypted", "verified"),
    ("imports", "feed", "import", "parsed", "indexed"),
]
QUIZ = [
    ("dispatches", "queue", "dispatch", "delivered", "acknowledged"),
    ("sessions", "workspace", "session", "cached", "synchronized"),
    ("rehearsals", "release", "rehearsal", "restored", "audited"),
]
TRAIN_WORDS = [
    (
        "Count distinct {k} values with a single {e} marked both {a} and {b}.",
        "Count distinct {k} values with some {e} marked {a} and some {e} marked {b}. They may differ.",
    ),
    (
        "How many groups identified by {k} recorded {b} together with {a} in one observation?",
        "How many groups identified by {k} recorded {b} and also recorded {a} at any time, together or apart?",
    ),
]
QUIZ_WORDS = [
    (
        "A {k} qualifies when the two flags {a} and {b} coincide. How many qualify?",
        "A {k} qualifies once its history contains each flag, {a} and {b}, regardless of whether they coincide. How many qualify?",
    ),
    (
        "Looking only at {e} records where {b} holds, how many different {k} values also show {a} on that record?",
        "Among all {k} values that ever show {b}, how many also show {a} somewhere in their records?",
    ),
]
# Repeated successes, one-sided histories, split evidence and an empty table.
FIXTURES = [
    [(1, 1, 1), (1, 1, 1), (2, 0, 1), (3, 1, 0)],
    [(1, 1, 0), (1, 0, 1), (2, 1, 1), (2, 0, 0), (3, 0, 1)],
    [(1, 0, 1), (1, 1, 0), (2, 1, 0), (2, 0, 1), (3, 0, 0)],
    [],
]


def build(root, quiz=False):
    root.mkdir(parents=True)
    tasks = []
    for table, k, e, a, b in QUIZ if quiz else TRAIN:
        schema = f"CREATE TABLE {table} ({k} INTEGER NOT NULL, {a} INTEGER NOT NULL, {b} INTEGER NOT NULL);"
        instruction = f"Return one SQLite query only. Each row records one {e}. Flags are independent integers, 1 for true and 0 for false. Count each qualifying {k} once."
        for i, words in enumerate(QUIZ_WORDS if quiz else TRAIN_WORDS):
            pair = f"{table}-{i}"
            sql = (
                [
                    f"SELECT COUNT(DISTINCT {k}) FROM {table} WHERE {a}=1 AND {b}=1",
                    f"SELECT COUNT(*) FROM (SELECT {k} FROM {table} GROUP BY {k} HAVING MAX({a})=1 AND MAX({b})=1)",
                ]
                if i == 0
                else [
                    f"SELECT COUNT(*) FROM (SELECT DISTINCT {k} FROM {table} WHERE {b}=1 AND {a}=1)",
                    f"SELECT COUNT(*) FROM (SELECT {k} FROM {table} WHERE {b}=1 INTERSECT SELECT {k} FROM {table} WHERE {a}=1)",
                ]
            )
            answers = [[], []]
            for rows in FIXTURES:
                groups = {g: [(x, y) for key, x, y in rows if key == g] for g, _, _ in rows}
                expected = [
                    sum((1, 1) in values for values in groups.values()),
                    sum(any(x for x, y in v) and any(y for x, y in v) for v in groups.values()),
                ]
                with closing(sqlite3.connect(":memory:")) as db:
                    db.execute(schema)
                    db.executemany(f"INSERT INTO {table} VALUES(?,?,?)", rows)
                    for j, query in enumerate(sql):
                        if db.execute(query).fetchall() != [(expected[j],)]:
                            raise ValueError(pair)
                        answers[j].append(expected[j])
            if answers[0][0] != answers[1][0] or answers[0] == answers[1]:
                raise ValueError(pair)
            for j, word in enumerate(words):
                tasks.append(
                    {
                        "id": f"{pair}-{j}",
                        "pair": pair,
                        "instruction": instruction,
                        "schema": schema,
                        "question": word.format(k=k, e=e, a=a, b=b),
                        "sql": sql[j],
                        "answers": answers[j],
                    }
                )
    dump_rows(root / "tasks.jsonl", tasks)
    if quiz:
        dump_rows(root / "prompts.jsonl", [{"id": t["id"], "messages": messages(t)} for t in tasks])
    else:
        export_training(root, tasks, random.Random(20261204))


if __name__ == "__main__":
    for split in ["practice", "quiz"]:
        build(Path(sys.argv[1]) / split, split == "quiz")
