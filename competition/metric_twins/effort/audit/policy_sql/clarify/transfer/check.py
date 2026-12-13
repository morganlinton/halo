"""Try both routing choices for every unchanged practice expression."""

import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from ...design import LESSONS, MODES, target
from ...fixtures import grade
from ...variety.design import lessons
from .design import LAYOUT, RULES, fixtures


def check():
    with TemporaryDirectory() as tmp:
        histories = fixtures(Path(tmp))
        matched = set()
        for expr in [v for _, v in LESSONS] + [v for i in range(6) for _, v, _ in lessons(i)]:
            for source in MODES:
                sql = target(LAYOUT, source, expr, "raw")
                options = {(mode, j) for mode in MODES for j in range(len(RULES))}
                for path, gold in histories:
                    with closing(sqlite3.connect(path)) as db:
                        result = {"columns": 2, "rows": db.execute(sql).fetchall()}
                    options = {k for k in options if grade(result, gold[k[0]][k[1]])[0] == "correct"}
                    if not options:
                        break
                matched.update(options)
        if any(j >= 4 for _, j in matched):
            raise ValueError("A primary rule can be copied")
        return sorted(matched)
