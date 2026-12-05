"""Choose a concrete counterexample from model predictions without using reference labels."""

import hashlib
import itertools
import math
import random
import re
import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from .....evaluate import execute, unwrap
from ..language import Schema, compile_query

SCHEMA = Schema("logs", "agent", "ticket", "id", "won", "bill")


def examples(question):
    # Each row describes the opener, a retry by the same agent and a handoff to a different one.
    numbers = [int(x) for x in re.findall(r"\b[0-9]{1,7}\b", question) if int(x) > 0]
    amounts = [(2, 1, 3), (1, 2, 1), (3, 3, 2), (5, 2, 5)]
    for n in numbers:
        amounts.extend(
            [
                (n, n + 1, max(1, n - 1)),
                (n + 1, n, n),
                (2 * n, n, n + 1),
                (n, 2 * n, 1),
                (max(1, n // 2), max(1, n - n // 2), n + 1),
            ]
        )
    rng = random.Random(30591)
    while len(amounts) < 32:
        amounts.append(tuple(rng.randint(1, 12000) for _ in range(3)))
    return [
        tuple(zip(flags, costs, strict=True))
        for costs in amounts[:32]
        for flags in itertools.product((0, 1), repeat=3)
    ]


def database(path, examples):
    with closing(sqlite3.connect(path)) as db:
        for mode, index in [("repeat_draws", 1), ("switch_draws", 2)]:
            db.execute(f"CREATE TABLE {mode}(sample,ok1,cost1,ok2,cost2)")
            db.executemany(
                f"INSERT INTO {mode} VALUES(?,?,?,?,?)", [(i, *row[0], *row[index]) for i, row in enumerate(examples)]
            )
        db.commit()


def fingerprint(path, answer, n):
    sql = unwrap(answer).strip().removesuffix(";").strip()
    try:
        compile_query(SCHEMA, sql)
    except ValueError:
        return None
    # Keep every candidate, including the expanded user expression, inside the SQLite sandbox.
    query = re.sub(r"^select\s+", "SELECT sample, ", sql, count=1, flags=re.I) + " ORDER BY sample"
    result = execute([path], query)[0]
    rows = result.get("rows", [])
    if result.get("columns") != 2 or len(rows) != n:
        return None
    if any(
        i != key or type(value) not in (int, float) or not math.isfinite(value) for i, (key, value) in enumerate(rows)
    ):
        return None
    return tuple(round(v, 8) for _, v in rows)


def signatures(question, candidates):
    cases = examples(question)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "probes"
        database(path, cases)
        cache = {sql: fingerprint(path, sql, len(cases)) for sql in dict.fromkeys(candidates.values())}
    return cases, {name: cache[sql] for name, sql in candidates.items() if cache[sql] is not None}


def choose(votes, asked=()):
    """Minimize surviving ordered vote pairs, with ties going to the first unused example."""
    if not votes:
        return None

    def loss(i):
        return sum(n * n for n in Counter(v[i] for v in votes.values()).values())

    return min((i for i in range(len(next(iter(votes.values())))) if i not in asked), key=loss, default=None)


def retain(votes, index, value):
    if type(value) not in (bool, int, float) or not math.isfinite(value):
        raise ValueError("Expected a finite number")
    return {k: v for k, v in votes.items() if v[index] == round(value, 8)}


def winner(votes, candidates):
    if not votes:
        return None
    sizes = Counter(votes.values())
    return min(
        votes, key=lambda k: (-sizes[votes[k]], len(candidates[k]), hashlib.sha256(candidates[k].encode()).digest(), k)
    )
