"""Unseen pricing rules for a within-model swap of the two SQL interfaces."""

import random
import sqlite3
from contextlib import closing
from itertools import permutations, product

from ..design import ARMS, MODES, prompt, target
from ..fixtures import average, grade
from ..language import Schema

LAYOUT = Schema("ci_events", "runner", "work_item", "execution_id", "merged", "usage")
RULES = [
    (
        "Retry a miss. Each backup costs its tokens plus a 700 token launch fee. What is total spend?",
        "Always pay for the first run. Only if it fails, pay 700 and the second bill. How much in all?",
        "cost1+(1-ok1)*(cost2+700)",
    ),
    (
        "Retry a miss. Each backup costs its tokens, plus a 700 token fee only if it fixes the issue. What is total spend?",
        "Always pay for the first run. Only if it fails, pay the second bill and add 700 for a successful recovery. How much in all?",
        "cost1+(1-ok1)*(cost2+700*ok2)",
    ),
    (
        "Run both. How many tokens went to individual attempts that failed?",
        "We launch twice. Add up the usage of the losing runs, even if another run won. What is the average sum per ticket?",
        "(1-ok1)*cost1+(1-ok2)*cost2",
    ),
    (
        "Run both. How many tokens went to tickets that stayed unresolved? Count zero on resolved tickets.",
        "We launch twice. Write off both bills only where neither attempt worked. What is the average write-off per incoming ticket?",
        "(1-ok1)*(1-ok2)*(cost1+cost2)",
    ),
    (
        "Retry a failure. How often do we solve the ticket while spending at most 6200 tokens in total?",
        "Stop once fixed. Give the fraction of incoming tickets fixed within an inclusive 6200 token budget across up to two attempts.",
        "(ok1 OR ok2)*(cost1+(1-ok1)*cost2<=6200)",
    ),
    (
        "Always launch both. How often do we solve the ticket while spending at most 6200 tokens in total?",
        "No early stopping. Give the fraction of incoming tickets fixed by either run within an inclusive 6200 token budget for both together.",
        "(ok1 OR ok2)*(cost1+cost2<=6200)",
    ),
    (
        "Run both. Earn 12000 credits per winning attempt. Deduct both token bills one for one. What is net credit?",
        "Launch twice. Two fixes earn two payouts of 12000, one earns one, none earns zero. What remains after paying every token?",
        "12000*(ok1+ok2)-cost1-cost2",
    ),
    (
        "Run both. Earn 12000 credits only if both attempts win. Deduct both token bills one for one. What is net credit?",
        "Launch twice. Two fixes earn a single payout of 12000, anything less earns zero. What remains after paying every token?",
        "12000*ok1*ok2-cost1-cost2",
    ),
]


def prompts():
    return [
        {"id": f"{arm}/0/{m}/{j}/{w}", "messages": [{"role": "user", "content": prompt(LAYOUT, mode, row[w], arm, w)}]}
        for arm in ARMS
        for m, mode in enumerate(MODES)
        for j, row in enumerate(RULES)
        for w in (0, 1)
    ]


def ledger(first, second):
    won, bill = first
    hit, fee = second
    total = bill + fee
    retry = bill if won else total
    wins = int(won) + int(hit)
    return [
        retry if won else retry + 700,
        retry + 700 if not won and hit else retry,
        sum(c for ok, c in (first, second) if not ok),
        0 if wins else total,
        bool(wins and retry <= 6200),
        bool(wins and total <= 6200),
        sum(12000 if ok else 0 for ok in (won, hit)) - total,
        (12000 if wins == 2 else 0) - total,
    ]


def truth(groups, mode, simulate=ledger):
    def start(left, right):
        def ticket(a, b):
            draws = permutations(a, 2) if mode == "repeat_draws" else product(a, b)
            return average(simulate(x, y) for x, y in draws)

        return average(ticket(a, b) for a, b in zip(left, right, strict=True))

    return list(zip(start(*groups), start(*reversed(groups)), strict=True))


def histories():
    for ok in (0, 1):
        yield [[[(ok, 3100)] * 2] for _ in range(2)]
    yield [[[(1, 3100), (0, 3100)]], [[(0, 3101), (1, 3099)]]]
    rng = random.Random(930271)
    for _ in range(17):
        n = rng.randint(2, 6)
        yield [
            [
                [
                    (rng.randrange(2), rng.choice([100, 3099, 3100, 3101, 6200, 6201, 19000]))
                    for _ in range(rng.randint(2, 6))
                ]
                for _ in range(n)
            ]
            for _ in range(2)
        ]


def suite(root, layout=LAYOUT, rules=RULES, samples=histories, simulate=ledger):
    tests = []
    for i, groups in enumerate(samples()):
        path = root / f"history-{i}"
        expected = {mode: truth(groups, mode, simulate) for mode in MODES}
        with closing(sqlite3.connect(path)) as db:
            db.execute(layout.ddl())
            for agent, tasks in zip("AB", groups, strict=True):
                for j, task in enumerate(tasks):
                    db.executemany(f"INSERT INTO {layout.table} VALUES(?,?,NULL,?,?)", [(agent, j, *r) for r in task])
            db.commit()
            for mode in MODES:
                for j, row in enumerate(rules):
                    rows = db.execute(target(layout, mode, row[2], "raw")).fetchall()
                    if grade({"columns": 2, "rows": rows}, expected[mode][j])[0] != "correct":
                        raise ValueError((mode, j, i))
        tests.append((path, expected))
    for mode in MODES:
        for j in range(0, len(rules), 2):
            if {g[mode][j] == g[mode][j + 1] for _, g in tests} != {True, False}:
                raise ValueError("Missing agreement or separation")
    return tests
