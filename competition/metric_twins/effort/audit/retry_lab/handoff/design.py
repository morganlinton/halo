"""Untrained transfer. Switch to the other agent instead of drawing twice from the same one."""

import sqlite3
from contextlib import closing
from itertools import product
from statistics import mean

from ...cell.field import grade

DDL = "CREATE TABLE logs(team TEXT, ticket INTEGER, attempt INTEGER PRIMARY KEY, fixed INTEGER, tokens INTEGER)"
INTRO = """Write one read-only SQLite query. Return just the query. Give exactly two rows and two columns, the starting team and the requested value. Do not round. Use real division.
Every ticket has attempts from exactly two teams A and B. Each row records one attempt. Fixed is 1 on success and 0 otherwise. Tokens are positive. Consider both starting orders. For each ticket independently draw one recorded attempt uniformly from each team. Give every ticket equal weight within each starting order. A fallback means using the OTHER team's draw. A self-join on matching ticket and different team can enumerate the draws. Do not assume equal numbers of attempts."""
# Each pair of phrasings asks for the same number. Adjacent metrics form meaning-changing twins.
WORDS = [
    (
        "If we hand off only after a failure, what is the expected total token spend?",
        "Charge the opening attempt in full. Add the other team's bill only on an opening miss. What is the average charge?",
    ),
    (
        "If we always pay both teams, what is the expected total token spend?",
        "Both teams run even if the first succeeds. How large a combined bill should I expect?",
    ),
    (
        "What fraction of all tickets does the fallback rescue after an opening failure?",
        "Give the probability that the starter misses and its counterpart fixes the ticket, including immediate wins in the denominator.",
    ),
    (
        "What fraction of all tickets end up fixed with fallback after failure?",
        "Count a win by either team as a single resolution. How likely is resolution under this two-team policy?",
    ),
    (
        "With handoff on failure, what is the expected backup-only bill per incoming ticket, including zeros?",
        "Charge nothing if the starter fixes it. Otherwise charge only the other team. What is the average?",
    ),
    (
        "With handoff on failure, what backup bill do we avoid on average versus paying both teams? Include zeros.",
        "If the first team wins, credit the tokens the second would have used. Otherwise credit zero. What is the average credit?",
    ),
    (
        "Only hand off failures when the first attempt used at most 100000 tokens. What is the expected total token bill?",
        "A failed starter unlocks the backup if its spend is no greater than 100000 tokens. Average all executed charges per ticket.",
    ),
    (
        "Only hand off failures when the first attempt used at most 100000 tokens. What fraction of tickets end up fixed?",
        "A failed starter unlocks the backup if its spend is no greater than 100000 tokens. What is the overall probability of a fix?",
    ),
]
EXPR = [
    "x.tokens+(1-x.fixed)*y.tokens",
    "x.tokens+y.tokens",
    "(1-x.fixed)*y.fixed",
    "(x.fixed OR y.fixed)",
    "(1-x.fixed)*y.tokens",
    "x.fixed*y.tokens",
    "x.tokens+(1-x.fixed)*(x.tokens<=100000)*y.tokens",
    "(x.fixed OR (x.tokens<=100000 AND y.fixed))",
]


def prompts():
    return [
        {"id": f"{i}/{s}", "messages": [{"role": "user", "content": INTRO + "\n" + DDL + ";\n" + q}]}
        for i, pair in enumerate(WORDS)
        for s, q in enumerate(pair)
    ]


def reference(i):
    return f"SELECT team,AVG(v) FROM (SELECT x.team, x.ticket, AVG(1.0*({EXPR[i]})) v FROM logs x JOIN logs y ON x.ticket=y.ticket AND x.team<>y.team GROUP BY x.team,x.ticket) GROUP BY team"


def simulate(first, second):
    won, bill = first
    fixed, cost = second
    retry = not won
    limited = retry and bill <= 100000
    return [
        bill + cost if retry else bill,
        bill + cost,
        retry and fixed,
        won or fixed,
        cost if retry else 0,
        0 if retry else cost,
        bill + cost if limited else bill,
        won or (limited and fixed),
    ]


def average(rows):
    return [mean(v) for v in zip(*rows, strict=True)]


def truth(groups):
    def start(a, b):
        return average(
            average(simulate(x, y) for x, y in product(first, second)) for first, second in zip(a, b, strict=True)
        )

    return list(zip(start(*groups), start(*reversed(groups)), strict=True))


def make(path, groups):
    expected = truth(groups)
    with closing(sqlite3.connect(path)) as db:
        db.execute(DDL)
        for team, tasks in zip("AB", groups, strict=True):
            for i, task in enumerate(tasks):
                db.executemany(
                    "INSERT INTO logs(team,ticket,fixed,tokens) VALUES(?,?,?,?)", [(team, i, *row) for row in task]
                )
        db.commit()
        for i, gold in enumerate(expected):
            rows = db.execute(reference(i)).fetchall()
            if grade({"columns": 2, "rows": rows}, gold) != ("correct", "same_rank"):
                raise ValueError((i, path))
    return expected


def tiny():
    yield [[[(0, 100000), (1, 90000)]], [[(1, 300000), (0, 6000)]]]
    yield [[[(0, 100001), (1, 1)], [(0, 12)] * 3], [[(1, 20)] * 4, [(0, 10), (1, 10)]]]
    yield [[[(1, 1)] * 2], [[(1, 1)] * 2]]
    yield [[[(0, 1)] * 2], [[(0, 1)] * 2]]
