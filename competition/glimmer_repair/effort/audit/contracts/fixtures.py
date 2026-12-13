"""Independent enumeration of possible draws, with deterministic small histories."""

import random
import sqlite3
from contextlib import closing
from itertools import combinations
from statistics import mean

from ..cell.field import grade
from .design import QUIZ_RULES, TRAIN_RULES, query


def histories(seed):
    # First log deliberately hides several distinctions. Others separate them.
    yield [[(3, 3)], [(0, 3)]]
    yield [[(1, 4)], [(3, 4)]]
    yield [[(4, 4)], [(3, 3)]]
    yield [[(1, 3), (6, 6)], [(2, 4), (1, 4)]]
    yield [[(0, 4), (0, 6)], [(2, 4), (4, 5), (0, 3)]]
    yield [[(1, 3), (2, 6)], [(2, 6), (1, 3)]]
    rng = random.Random(seed)
    for _ in range(12):
        yield [[(rng.randint(0, n), n) for n in rng.choices(range(3, 10), k=rng.randint(1, 5))] for _ in range(2)]


def truth(rows, quiz):
    def draw(size, predicate):
        return mean(mean(predicate(sum(v)) for v in combinations([1] * w + [0] * (n - w), size)) for w, n in rows)

    wins = sum(w for w, n in rows)
    trials = sum(n for w, n in rows)
    rate = (wins / trials, mean(w / n for w, n in rows))
    result = [
        rate,
        (draw(2, lambda x: x >= 1), draw(2, lambda x: x == 2)),
        (draw(2, lambda x: x == 1), draw(2, lambda x: x != 1)),
        (trials - wins, sum(n for w, n in rows if not w)),
        (mean(w / n > 0.5 for w, n in rows), mean(w / n >= 0.5 for w, n in rows)),
        (mean(w > 0 for w, n in rows), mean(w == n for w, n in rows)),
    ]
    if quiz:
        eligible = [(w, n) for w, n in rows if w]
        result.extend(
            [
                (
                    mean(1 - w / n for w, n in eligible) if eligible else 0,
                    1 - wins / sum(n for w, n in eligible) if eligible else 0,
                ),
                (draw(3, lambda x: x == 3), draw(3, lambda x: x > 0)),
            ]
        )
    else:
        result.extend([rate, (draw(2, lambda x: x == 0), draw(2, lambda x: x == 1))])
    return [v for pair in result for v in pair]


def make(path, layout, groups, quiz):
    t, a, k, g, n = layout.table, layout.agent, layout.task, layout.good, layout.total
    expected = list(zip(*(truth(rows, quiz) for rows in groups), strict=True))
    with closing(sqlite3.connect(path)) as c:
        suffix = {"raw": g + " INTEGER", "join": "code INTEGER UNIQUE"}.get(layout.kind, f"{g} INTEGER,{n} INTEGER")
        c.execute(f"CREATE TABLE {t}({a} TEXT,{k} INTEGER,{suffix})")
        if layout.kind == "join":
            c.execute(f"CREATE TABLE outcomes(code INTEGER PRIMARY KEY,{g} INTEGER,{n} INTEGER)")
        for agent, rows in zip("BA", reversed(groups), strict=True):
            for i, (w, count) in enumerate(rows):
                if layout.kind == "raw":
                    c.executemany(f"INSERT INTO {t} VALUES(?,?,?)", [(agent, i, int(j < w)) for j in range(count)])
                elif layout.kind == "join":
                    code = 100 * (agent == "B") + i
                    c.execute(f"INSERT INTO {t} VALUES(?,?,?)", (agent, i, code))
                    c.execute("INSERT INTO outcomes VALUES(?,?,?)", (code, w, count))
                else:
                    c.execute(
                        f"INSERT INTO {t} VALUES(?,?,?,?)",
                        (agent, i, count - w if layout.kind == "loss" else w, count),
                    )
        c.commit()
        rules = QUIZ_RULES if quiz else TRAIN_RULES
        for i, gold in enumerate(expected):
            rows = c.execute(query(layout, rules[i // 2][i % 2], "direct")).fetchall()
            if grade({"columns": 2, "rows": rows}, gold) != ("correct", "same_rank"):
                raise ValueError((path, i, gold, rows))
    return expected


def suite(root, layout, index, quiz):
    out = []
    for j, groups in enumerate(histories(80100 * int(quiz) + index)):
        p = root / f"{index}-{j}"
        out.append((p, make(p, layout, groups, quiz)))
    for i in range(0, 16, 2):
        if not any(g[i] != g[i + 1] for _, g in out) or not any(g[i] == g[i + 1] for _, g in out):
            raise ValueError((layout, i))
    return out
