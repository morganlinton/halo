"""Independent policy simulation over all eligible pairs of recorded attempts."""

import random
import sqlite3
from contextlib import closing
from itertools import permutations, product
from statistics import mean

from ..cell.field import grade
from .design import LESSONS, MODES, QUIZ, target


def simulate(first, backup, test):
    win, bill = first
    hit, fee = backup
    solved = win or hit
    rescue = not win and hit
    retry = 0 if win else fee
    verify = fee if win else 0
    if not test:
        return [
            win,
            solved,
            bill + fee,
            bill + retry,
            retry,
            rescue,
            not solved,
            win and hit,
            win != hit,
            verify,
            bill + fee if bill > 3000 else bill,
            win and bill <= 3000,
            1 if win else 2,
            (8000 if win else 0) - bill,
            bill if not win else bill + fee,
            0 if win else bill,
        ]
    reward = 90000 if solved else 0
    return [
        rescue,
        solved,
        bill + retry,
        bill + verify,
        win and hit,
        not solved,
        retry,
        verify,
        bill + retry if bill < 75000 else bill,
        bill + retry if bill <= 75000 else bill,
        reward - bill - retry,
        reward - bill - fee,
        win if bill <= fee else hit,
        win if bill >= fee else hit,
        bill + retry if hit else bill,
        bill if hit else bill + retry,
    ]


def average(rows):
    return [mean(v) for v in zip(*rows, strict=True)]


def truth(groups, mode, test):
    def start(a, b):
        def task(left, right):
            draws = permutations(left, 2) if mode == "repeat_draws" else product(left, right)
            return average(simulate(x, y, test) for x, y in draws)

        return average(task(x, y) for x, y in zip(a, b, strict=True))

    return list(zip(start(*groups), start(*reversed(groups)), strict=True))


def synthetic(seed):
    yield [[[(0, 75000), (1, 50000)]], [[(1, 75000), (0, 50001)]]]
    yield [[[(1, 3)] * 2], [[(1, 3)] * 2]]
    yield [[[(0, 3)] * 2], [[(0, 3)] * 2]]
    yield [[[(1, 3), (0, 3)]], [[(1, 3), (0, 3)]]]
    rng = random.Random(seed)
    for _ in range(12):
        n = rng.randint(2, 6)
        yield [
            [
                [
                    (rng.randrange(2), rng.choice([1, 3000, 74999, 75000, 75001, 170000]))
                    for _ in range(rng.randint(2, 5))
                ]
                for _ in range(n)
            ]
            for _ in range(2)
        ]


def make(path, schema, groups, test):
    expected = {mode: truth(groups, mode, test) for mode in MODES}
    with closing(sqlite3.connect(path)) as db:
        db.execute(schema.ddl())
        for agent, tasks in zip("AB", groups, strict=True):
            for i, task in enumerate(tasks):
                db.executemany(f"INSERT INTO {schema.table} VALUES(?,?,NULL,?,?)", [(agent, i, *r) for r in task])
        db.commit()
        for mode in MODES:
            for j, row in enumerate(QUIZ if test else LESSONS):
                result = db.execute(target(schema, mode, row[-1], "raw")).fetchall()
                if grade({"columns": 2, "rows": result}, expected[mode][j]) != ("correct", "same_rank"):
                    raise ValueError((mode, j, path))
    return expected


def suite(root, schema, prefix, groups, test=True):
    return [
        (path, make(path, schema, rows, test)) for i, rows in enumerate(groups) for path in [root / f"{prefix}-{i}"]
    ]
