"""Check lessons against hand-written arithmetic and audit copying on fresh histories."""

import random
import sqlite3
from contextlib import closing
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ..crossover.design import suite
from ..design import LESSONS, MODES, target
from ..fixtures import grade
from .design import LAYOUT, QUIZ, ledger, lessons


def samples():
    yield [[[(ok, 870)] * 2 for ok in (1, 1, 0)] for _ in range(2)]
    yield [[[(0, 870)] * 2] for _ in range(2)]
    yield [[[(1, 870)] * 2] for _ in range(2)]
    yield [[[(0, 1740), (1, 870)]], [[(1, 870), (0, 1740), (1, 871)]]]
    rng = random.Random(731291)
    for _ in range(16):
        n = rng.randint(2, 6)
        yield [
            [
                [
                    (rng.randrange(2), rng.choice([1, 89, 90, 869, 870, 871, 1739, 1740, 1741, 4750]))
                    for _ in range(rng.randint(2, 5))
                ]
                for _ in range(n)
            ]
            for _ in range(2)
        ]


def tests(root):
    return suite(root, LAYOUT, QUIZ, samples, ledger)


def verify():
    rows = [r for i in range(6) for r in lessons(i)]
    if len({r[1] for r in rows}) != 96:
        raise ValueError("Repeated expression")
    costs = [1, 870, *[n + d for n in (1200, 2400, 4800, 9600, 19200, 38400) for d in (-1, 0, 1)]]
    cases = list(product((0, 1), (0, 1), costs, costs))
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE draws(ok1,ok2,cost1,cost2)")
        db.executemany("INSERT INTO draws VALUES(?,?,?,?)", cases)
        for question, expr, fn in rows:
            values = db.execute("SELECT " + expr + " FROM draws ORDER BY rowid").fetchall()
            if any(v != fn(*args) for (v,), args in zip(values, cases, strict=True)):
                raise ValueError(question)
    # Only project-authored reference expressions run here. Predictions always use the isolated evaluator.
    with TemporaryDirectory() as tmp:
        histories = tests(Path(tmp))
        for expr in [e for _, e, _ in rows] + [e for _, e in LESSONS]:
            for source in MODES:
                sql = target(LAYOUT, source, expr, "raw")
                candidates = set(product(MODES, range(len(QUIZ))))
                for path, gold in histories:
                    with closing(sqlite3.connect(path)) as db:
                        result = {"columns": 2, "rows": db.execute(sql).fetchall()}
                    candidates = {k for k in candidates if grade(result, gold[k[0]][k[1]])[0] == "correct"}
                    if not candidates:
                        break
                if candidates:
                    raise ValueError((expr, candidates))


if __name__ == "__main__":
    verify()
