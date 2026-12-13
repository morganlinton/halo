"""Same facts and question, different physical names. Change stale data without changing truth."""

import random
import sqlite3
from contextlib import closing

from ..cell.field import grade
from ..contracts.design import COMMON
from ..contracts.fixtures import truth as earlier

QUESTIONS = [
    (
        "If I pick a recorded run uniformly, how often is the outcome good?",
        "If I give every ticket equal influence, what is the mean fraction of good runs?",
    ),
    (
        "What share of tickets have a good outcome in their history?",
        "What share of tickets have nothing but good outcomes?",
    ),
    (
        "How many runs went badly, including on tickets later resolved?",
        "How many runs went badly on tickets with no good outcome at all?",
    ),
    (
        "On what share of tickets do good outcomes strictly outnumber bad ones?",
        "On what share of tickets do good outcomes match or outnumber bad ones?",
    ),
    (
        "Sample a ticket uniformly and draw two distinct runs uniformly from it. What is the chance of seeing a good outcome in at least one draw?",
        "Sample a ticket uniformly and draw two distinct runs uniformly from it. What is the chance of seeing good outcomes in both draws?",
    ),
    (
        "Sample a ticket uniformly and draw two distinct runs uniformly from it. What is the chance the two results differ?",
        "Sample a ticket uniformly and draw two distinct runs uniformly from it. What is the chance the two results agree?",
    ),
    (
        "Of all recorded runs, what fraction belong to tickets with a mixture of good and bad outcomes?",
        "Of all tickets, what fraction have a mixture of good and bad outcomes?",
    ),
    ("Count tickets with precisely one bad outcome.", "Count tickets with precisely one good outcome."),
]
# table, agent, ticket, signal, total, obsolete signal, obsolete total
SCHEMAS = [
    ("ledger", "solver", "ticket", "result_count", "run_count", None, None),
    ("snap", "unit", "work_id", "c17", "c04", None, None),
    ("snap", "unit", "work_id", "c17", "c04", "w", "n"),
    ("snap", "unit", "work_id", "n", "w", "c17", "c04"),
]


def ddl(layout):
    t, a, k, c, d, x, y = SCHEMAS[layout]
    cols = [a, k, c, d] if x is None else [a, k, "c17", "c04", "w", "n"]
    return f"CREATE TABLE {t}(" + ", ".join(v + (" TEXT" if v == a else " INTEGER") for v in cols) + ")"


def prompt(which, layout, q):
    _, a, k, c, d, x, y = SCHEMAS[layout]
    signal = "bad" if which else "good"
    obsolete = f" {x} and {y} describe an earlier snapshot and must be ignored." if x else ""
    return f"""Write one read-only SQLite query only. Give exactly one row per agent. Return the agent ID then the requested metric. Never round. Use real division for fractions. Bind every name to the supplied schema and use only current counts.
{ddl(layout)};
Each row describes a ticket for one agent. Agent ID is {a}. Ticket ID is {k}. Every run is either good or bad. The current snapshot has {d} total runs and {c} {signal} outcomes. Every ticket has at least two runs.{obsolete}
{q}"""


def prompts():
    return [
        {"id": f"bind/{which}/{layout}/{i}/{s}", "messages": [{"role": "user", "content": prompt(which, layout, q)}]}
        for which in range(2)
        for layout in range(4)
        for i, pair in enumerate(QUESTIONS)
        for s, q in enumerate(pair)
    ]


def histories():
    yield [[(2, 2)], [(0, 2)]]
    yield [[(1, 2), (4, 6)], [(2, 4), (1, 5)]]
    yield [[(1, 2)], [(1, 2)]]
    yield [[(1, 4)], [(3, 4)]]
    rng = random.Random(361799)
    for _ in range(16):
        yield [[(rng.randint(0, n), n) for n in rng.choices(range(2, 10), k=rng.randint(1, 6))] for _ in range(2)]


def truth(rows):
    values = earlier(rows, False)[:12]
    mixed = [n for w, n in rows if 0 < w < n]
    return values + [
        sum(mixed) / sum(n for _, n in rows),
        len(mixed) / len(rows),
        sum(n - w == 1 for w, n in rows),
        sum(w == 1 for w, n in rows),
    ]


def reference(which, layout, i):
    t, a, _, c, d, _, _ = SCHEMAS[layout]
    expr = [e for pair in COMMON for _, e in pair] + [
        "1.0*SUM(CASE WHEN w>0 AND w<n THEN n ELSE 0 END)/SUM(n)",
        "AVG(w>0 AND w<n)",
        "SUM(n-w=1)",
        "SUM(w=1)",
    ]
    good = f"{d}-{c}" if which else c
    return f"SELECT agent, {expr[i]} FROM (SELECT {a} AS agent,{good} AS w,{d} AS n FROM {t}) GROUP BY agent"


def make(path, groups, which, layout, changed):
    t, a, k, c, d, x, y = SCHEMAS[layout]
    expected = list(zip(*(truth(g) for g in groups), strict=True))
    with closing(sqlite3.connect(path)) as db:
        db.execute(ddl(layout))
        for agent, rows in zip("AB", groups, strict=True):
            for j, (w, n) in enumerate(rows):
                count = n - w if which else w
                row = {a: agent, k: j, c: count, d: n}
                if x:
                    row.update({x: (n - count + int(agent == "B") if changed else count), y: n + 2 if changed else n})
                db.execute(
                    f"INSERT INTO {t} ({','.join(row)}) VALUES ({','.join('?' for _ in row)})", list(row.values())
                )
        db.commit()
        for i, gold in enumerate(expected):
            rows = db.execute(reference(which, layout, i)).fetchall()
            if grade({"columns": 2, "rows": rows}, gold) != ("correct", "same_rank"):
                raise ValueError((path, i))
    return expected


def suite(root, which, layout):
    out = []
    for j, groups in enumerate(histories()):
        for changed in range(2 if layout >= 2 else 1):
            path = root / f"{which}-{layout}-{j}-{changed}"
            out.append((path, make(path, groups, which, layout, changed)))
    return out
