"""Construct matched training examples whose inputs differ in one binary cell."""

import itertools
import random
import sqlite3
from collections import defaultdict
from contextlib import closing
from functools import cache

# Rows are chronological. Each has a group and two independent binary signals.
TRAIN = [
    ("runs", "task", "seq", "built", "tested"),
    ("checks", "patch", "stamp", "clean", "merged"),
    ("jobs", "pipeline", "tick", "green", "released"),
    ("probes", "endpoint", "serial", "alive", "ready"),
    ("rollouts", "cluster", "ordinal", "stable", "promoted"),
    ("scans", "module", "step", "parsed", "indexed"),
    ("trials", "commit_id", "moment", "fast", "correct"),
    ("sessions", "agent", "turn", "finished", "approved"),
]
TEST = [
    ("replays", "incident", "event_id", "recovered", "documented"),
    ("dispatches", "worker", "dispatch_id", "received", "completed"),
    ("snapshots", "repository", "snapshot_id", "copied", "verified"),
    ("migrations", "tenant", "migration_id", "applied", "audited"),
]
TOPICS = ("together", "unit", "time", "failure", "quantifier", "signal")
TRAIN_WORDS = [
    (
        "Count groups with {a} and {b} on the same row.",
        "Count groups with {a} and {b} anywhere, possibly on different rows.",
    ),
    ("Count rows with {a}.", "Count distinct groups with {a}."),
    ("Count groups with {a} on their first row.", "Count groups with {a} on their last row."),
    ("Count rows without {a}.", "Count all rows belonging to groups that never have {a}."),
    ("Count groups where any row has {a}.", "Count groups where every row has {a}."),
    ("Count rows marked {a}, ignoring {b}.", "Count rows marked {b}, ignoring {a}."),
]
TEST_WORDS = [
    (
        "How many {g} histories contain an individual event that recorded both {b} and {a}?",
        "How many {g} histories contain evidence of each of {b} and {a}? Separate events qualify.",
    ),
    (
        "Give the total number of observations marked {a}, including repeats for a {g}.",
        "Give the number of different {g} values represented among observations marked {a}.",
    ),
    (
        "For how many {g} values was the opening observation marked {a}?",
        "For how many {g} values was the closing observation marked {a}?",
    ),
    (
        "What is the volume of individual observations missing the {a} signal?",
        "What is the observation volume contributed by {g} histories entirely devoid of the {a} signal?",
    ),
    (
        "How many {g} histories recorded {a} at least once?",
        "How many {g} histories recorded {a} without exception from start to finish?",
    ),
    ("How often was {a} recorded, irrespective of {b}?", "How often was {b} recorded, irrespective of {a}?"),
]


def oracle(rows):
    groups = defaultdict(list)
    for g, a, b in rows:
        groups[g].append((a, b))
    histories = list(groups.values())
    return [
        (sum((1, 1) in h for h in histories), sum(any(a for a, b in h) and any(b for a, b in h) for h in histories)),
        (sum(a for g, a, b in rows), sum(any(a for a, b in h) for h in histories)),
        (sum(h[0][0] for h in histories), sum(h[-1][0] for h in histories)),
        (sum(1 - a for g, a, b in rows), sum(len(h) for h in histories if not any(a for a, b in h))),
        (sum(any(a for a, b in h) for h in histories), sum(all(a for a, b in h) for h in histories)),
        (sum(a for g, a, b in rows), sum(b for g, a, b in rows)),
    ]


@cache
def choices(topic, side):
    for size in range(1, 5):
        pairs = []
        for bits in itertools.product((0, 1), repeat=3 * size):
            rows = tuple(zip(bits[::3], bits[1::3], bits[2::3], strict=True))
            left = oracle(rows)[topic]
            if left[0] != left[1]:
                continue
            for i in range(len(bits)):
                changed = bits[:i] + (1 - bits[i],) + bits[i + 1 :]
                other = tuple(zip(changed[::3], changed[1::3], changed[2::3], strict=True))
                right = oracle(other)[topic]
                if left[side] == right[side] and right[0] != right[1]:
                    pairs.append((rows, other, left[side]))
        if pairs:
            return pairs
    raise ValueError((topic, side))


def ddl(domain, joined=False):
    t, g, i, a, b = domain
    start = f"CREATE TABLE {t} ({g} INTEGER NOT NULL, {i} INTEGER PRIMARY KEY"
    flags = f"{a} INTEGER NOT NULL, {b} INTEGER NOT NULL);"
    if joined:
        return start + f"); CREATE TABLE signals ({i} INTEGER PRIMARY KEY, " + flags
    return start + ", " + flags


def queries(domain, joined=False):
    t, g, i, a, b = domain
    source = f"(SELECT * FROM {t} JOIN signals USING ({i}))" if joined else t
    count = f"SELECT COUNT(*) FROM {source} WHERE "
    distinct = f"SELECT COUNT(DISTINCT {g}) FROM {source} WHERE "

    def grouped(cond):
        return f"SELECT COUNT(*) FROM (SELECT {g} FROM {source} GROUP BY {g} HAVING {cond})"

    return [
        (distinct + f"{a}=1 AND {b}=1", grouped(f"MAX({a})=1 AND MAX({b})=1")),
        (count + f"{a}=1", distinct + f"{a}=1"),
        tuple(count + f"{a}=1 AND {i} IN (SELECT {fn}({i}) FROM {source} GROUP BY {g})" for fn in ("MIN", "MAX")),
        (count + f"{a}=0", count + f"{g} NOT IN (SELECT {g} FROM {source} WHERE {a}=1)"),
        (grouped(f"MAX({a})=1"), grouped(f"MIN({a})=1")),
        (count + f"{a}=1", count + f"{b}=1"),
    ]


def records(rows):
    return [(g, j * 3 + 2, a, b) for j, (g, a, b) in enumerate(rows)]


def check(domain, rows, joined=False, path=":memory:"):
    with closing(sqlite3.connect(path)) as db:
        db.executescript(ddl(domain, joined))
        data = records(rows)
        if joined:
            db.executemany(f"INSERT INTO {domain[0]} VALUES (?,?)", [r[:2] for r in data])
            db.executemany("INSERT INTO signals VALUES (?,?,?)", [r[1:] for r in reversed(data)])
        else:
            db.executemany(f"INSERT INTO {domain[0]} VALUES (?,?,?,?)", data)
        db.commit()
        for pair, values in zip(queries(domain, joined), oracle(rows), strict=True):
            for sql, value in zip(pair, values, strict=True):
                if db.execute(sql).fetchall() != [(value,)]:
                    raise ValueError((sql, rows))


def prompt(domain, topic, side, test=False, joined=False):
    _, g, i, a, b = domain
    question = (TEST_WORDS if test else TRAIN_WORDS)[topic][side].format(g=g, a=a, b=b)
    link = f" Each event has exactly one signals row with the same {i}." if joined else ""
    return (
        f"Write one read-only SQLite query. Output SQL only. Return a single count. "
        f"Each event belongs to group {g}. Larger {i} means later. Flags are 1 when present and 0 otherwise."
        + link
        + "\n"
        + ddl(domain, joined)
        + "\n"
        + question
    )


def histories():
    yield []
    for n in (1, 2):
        yield from itertools.product(list(itertools.product((0, 1), repeat=3)), repeat=n)
    rng = random.Random(47191)
    for i in range(24):
        yield [(rng.randrange(4), rng.randrange(2), rng.randrange(2)) for _ in range(3 + i % 9)]
