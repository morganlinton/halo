"""Replay policies on ordered samples. Model queries never see individual histories."""

import hashlib
import math
import random
import sqlite3
from collections import defaultdict
from contextlib import closing
from itertools import combinations, permutations
from statistics import mean

from ..cell.field import SHA, grade
from ..witness.scope_score import read
from .design import LESSONS, QUESTIONS, query


def simulate(first, backup, test):
    won, bill = first
    again, fee = backup
    solved = bool(won or again)
    retry = 0 if won else fee
    total = bill + retry
    rescue = bool(not won and again)
    if not test:
        return [
            won,
            solved,
            bill,
            total,
            bill + fee,
            rescue,
            retry,
            won and again,
            not solved,
            1 if won else 2,
            0 if won else bill,
            fee if won else 0,
        ]
    return [
        won,
        solved,
        bill + fee,
        total,
        retry,
        fee if won else 0,
        rescue,
        not solved,
        total if bill <= 5000 else bill,
        total if bill < 5000 else bill,
        (10000 if won else 0) - bill,
        (10000 if solved else 0) - total,
        solved and total <= 8000,
        solved and bill + fee <= 8000,
        fee if won and again else 0,
        fee if won and not again else 0,
    ]


def values(tasks, test=True):
    def one(rows):
        return [mean(v) for v in zip(*(simulate(x, y, test) for x, y in permutations(rows, 2)), strict=True)]

    return [mean(v) for v in zip(*map(one, tasks), strict=True)]


def synthetic(seed):
    rng = random.Random(seed)
    yield [[[(1, 5000), (0, 3000)]], [[(0, 5000), (1, 3001)]]]
    yield [[[(0, 1000), (0, 1000)]], [[(0, 1000), (0, 1000)]]]
    yield [[[(1, 2000), (1, 3000)]], [[(1, 2000), (1, 3000)]]]
    yield [[((1, 2000), (0, 2000))], [((0, 4000), (1, 4000))]]
    for _ in range(15):
        yield [
            [
                [
                    (rng.randrange(2), rng.choice([1, 2000, 2999, 3000, 5000, 5001, 8500, 21000]))
                    for _ in range(rng.randint(2, 5))
                ]
                for _ in range(rng.randint(2, 6))
            ]
            for _ in range(2)
        ]


def historical(path, *, cap=4):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("METR snapshot mismatch")
    agents = defaultdict(lambda: defaultdict(list))
    seen = set()
    for row in read(path):
        uid = row["run_id"]
        if uid in seen:
            raise ValueError("Repeated run")
        seen.add(uid)
        n = row["tokens_count"]
        if (
            row["alias"] == "human"
            or not row["task_version"]
            or n is None
            or not math.isfinite(n)
            or n <= 0
            or int(n) != n
        ):
            continue
        task = tuple(row[k] for k in ("task_source", "task_id", "task_version"))
        agents[row["alias"]][task].append((str(uid), row["score_binarized"], int(n)))

    def key(obj):
        return hashlib.sha256(repr(("retry-v1", obj)).encode()).digest()

    count = 0
    for a, b in sorted(combinations(sorted(agents), 2), key=key):
        common = [t for t in agents[a].keys() & agents[b].keys() if min(len(agents[x][t]) for x in (a, b)) >= 2]
        if len(common) < 30:
            continue
        tasks = sorted(common, key=key)[:8]
        groups = [
            [[r[1:] for r in sorted(agents[x][t], key=lambda row: key(row[0]))[:cap]] for t in tasks] for x in (a, b)
        ]
        yield groups
        count += 1
        if count == 60:
            return
    raise ValueError("Fewer than 60 eligible comparisons")


def make(path, layout, groups, test):
    expected = list(zip(*(values(g, test) for g in groups), strict=True))
    serial = 0
    with closing(sqlite3.connect(path)) as db:
        for table in layout.tables():
            db.execute("CREATE TABLE " + table)
        for agent, tasks in zip("AB", groups, strict=True):
            for task, rows in enumerate(tasks):
                for win, cost in rows:
                    serial += 1
                    row = (agent, task, serial, win, cost)
                    if layout.split:
                        db.execute(f"INSERT INTO {layout.table} VALUES(?,?,?)", row[:3])
                        db.execute("INSERT INTO usage VALUES(?,?,?)", row[2:])
                    else:
                        db.execute(f"INSERT INTO {layout.table} VALUES(?,?,?,?,?)", row)
        db.commit()
        for i, (_, expr) in enumerate(QUESTIONS if test else LESSONS):
            for arm in ("nested", "staged"):
                rows = db.execute(query(layout, expr, arm)).fetchall()
                if grade({"columns": 2, "rows": rows}, expected[i]) != ("correct", "same_rank"):
                    raise ValueError((path, i, arm))
    return expected


def suite(root, layout, index, groups, test=True):
    out = []
    for j, histories in enumerate(groups):
        path = root / f"{index}-{j}"
        out.append((path, make(path, layout, histories, test)))
    return out
