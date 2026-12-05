"""A synthetic routing audit. No training generator or training templates are used."""

import json
import sqlite3
from collections import defaultdict
from pathlib import Path

DDL = """CREATE TABLE calls(ticket TEXT, position INTEGER, asked TEXT, served TEXT,
 depth TEXT, green INTEGER, signed INTEGER, cents INTEGER, PRIMARY KEY(ticket,position));
CREATE TABLE labels(ticket TEXT, tag TEXT, PRIMARY KEY(ticket,tag));"""
RULES = """Write one read-only SQLite query. Return SQL only. Return one scalar for the entire log.
Count tickets once unless asked about calls. Position starts at 1. Each call costs cents.
Asked and served are model names. Depth is actual effort. Green and signed are independent
0/1 flags for passing tests and reviewer approval on that call. Labels can repeat across tickets.
Round ratios to four decimal places, return NULL for an empty denominator and zero for empty totals."""
GUIDE = """Before writing SQL, identify the population, unit, event and grouping key. Keep failed
work in spend when requested. Check whether conditions must hold on the same row. Avoid multiplying
rows through joins. Use floating division. Two examples from a different database follow.
For scans(parcel,step,ok,fee), how many parcels cleared on arrival?
SELECT COUNT(DISTINCT parcel) FROM scans WHERE step=1 AND ok=1
What was total spend per parcel that ever cleared, including wasted fees?
SELECT ROUND(1.0*SUM(fee)/NULLIF(COUNT(DISTINCT CASE WHEN ok=1 THEN parcel END),0),4) FROM scans"""


# Each triple describes a question, reference SQL and independent Python calculation.
def ratio(n, d):
    return round(n / d, 4) if d else None


def cases(rows, bugs):
    groups = defaultdict(list)
    for r in rows:
        groups[r[0]].append(r)
    tickets = list(groups.values())
    count = "SELECT COUNT(DISTINCT ticket) FROM calls WHERE "
    both = "green=1 AND signed=1"
    spend = sum(r[7] for r in rows)
    approved = {r[0] for r in rows if r[6]}
    for name, variants in [
        (
            "routing",
            [
                (
                    f"How many calls {phrase} Cedar?",
                    f"SELECT COUNT(*) FROM calls WHERE {col}='Cedar'",
                    sum(r[i] == "Cedar" for r in rows),
                )
                for phrase, col, i in [("requested", "asked", 2), ("actually ran on", "served", 3)]
            ],
        ),
        (
            "retry",
            [
                (
                    f"How many tickets went green {phrase}?",
                    count + "green=1" + suffix,
                    sum(any(r[5] for r in t[:n]) for t in tickets),
                )
                for phrase, suffix, n in [
                    ("on the first shot", " AND position=1", 1),
                    ("at least once, allowing retries", "", None),
                ]
            ],
        ),
        (
            "review",
            [
                (
                    f"How many tickets got {phrase} on at least one call?",
                    count + col + "=1",
                    sum(any(r[i] for r in t) for t in tickets),
                )
                for phrase, col, i in [("a passing test run", "green", 5), ("reviewer signoff", "signed", 6)]
            ],
        ),
        (
            "alignment",
            [
                (
                    "How many tickets have both signals on the same call, green and signed?",
                    count + both,
                    sum(any(r[5] and r[6] for r in t) for t in tickets),
                ),
                (
                    "How many tickets have both signals somewhere in their history, even on separate calls? Count a ticket if it ever went green and ever got signed.",
                    "SELECT COUNT(*) FROM (SELECT ticket FROM calls GROUP BY ticket HAVING MAX(green)=1 AND MAX(signed)=1)",
                    sum(any(r[5] for r in t) and any(r[6] for r in t) for t in tickets),
                ),
            ],
        ),
        (
            "rate",
            [
                (
                    "What fraction of calls went green?",
                    "SELECT ROUND(AVG(green),4) FROM calls",
                    ratio(sum(r[5] for r in rows), len(rows)),
                ),
                (
                    "What fraction of tickets ever went green?",
                    "SELECT ROUND(1.0*COUNT(DISTINCT CASE WHEN green=1 THEN ticket END)/COUNT(DISTINCT ticket),4) FROM calls",
                    ratio(sum(any(r[5] for r in t) for t in tickets), len(tickets)),
                ),
            ],
        ),
        (
            "spend",
            [
                (
                    f"What did each distinct approved ticket cost on average in cents? Divide {phrase} by the number of tickets ever signed.",
                    f"SELECT ROUND(1.0*SUM(cents)/COUNT(DISTINCT CASE WHEN signed=1 THEN ticket END),4) FROM calls {where}",
                    ratio(amount, len(approved)),
                )
                for phrase, where, amount in [
                    ("all spend, including abandoned tickets", "", spend),
                    ("spend on signed calls only", "WHERE signed=1", sum(r[7] for r in rows if r[6])),
                ]
            ],
        ),
        (
            "depth",
            [
                (
                    f"How many tickets used high effort {phrase}?",
                    count + "depth='high'" + suffix,
                    sum(any(r[4] == "high" for r in t[:n]) for t in tickets),
                )
                for phrase, suffix, n in [("on their opening call", " AND position=1", 1), ("at any point", "", None)]
            ],
        ),
        (
            "labels",
            [
                (
                    f"How many {unit} had the bug label? A ticket label applies to every call on it.",
                    f"SELECT COUNT({expr}) FROM calls WHERE ticket IN (SELECT ticket FROM labels WHERE tag='bug')",
                    value,
                )
                for unit, expr, value in [
                    ("tickets", "DISTINCT ticket", len(bugs & groups.keys())),
                    ("calls", "*", sum(r[0] in bugs for r in rows)),
                ]
            ],
        ),
        (
            "snapshot",
            [
                (
                    f"How many tickets were green on their {word} call?",
                    count + f"green=1 AND position=(SELECT {fn}(position) FROM calls c WHERE c.ticket=calls.ticket)",
                    sum(t[i][5] for t in tickets),
                )
                for word, fn, i in [("earliest", "MIN", 0), ("latest", "MAX", -1)]
            ],
        ),
        (
            "billing",
            [
                (
                    f"How many cents did we spend on {phrase}?",
                    f"SELECT COALESCE(SUM(cents),0) FROM calls WHERE {cond}",
                    sum(r[7] for r in rows if pred(r)),
                )
                for phrase, cond, pred in [
                    ("calls that failed tests", "green=0", lambda r: not r[5]),
                    (
                        "all calls for tickets that never passed tests",
                        "ticket NOT IN (SELECT ticket FROM calls WHERE green=1)",
                        lambda r: r[0] not in {s[0] for s in rows if s[5]},
                    ),
                ]
            ],
        ),
    ]:
        for i, (question, sql, value) in enumerate(variants):
            yield {
                "id": f"{name}-{i}",
                "pair": name,
                "topic": name,
                "question": question,
                "sql": sql,
                "expected": value,
                "slot": None,
                "ordered": False,
            }


def build(root: Path):
    root.mkdir(parents=True)
    # One clean log, then rerouting, reversals, split evidence and no approvals.
    logs = [
        ["A1CCh1110", "B1PPl1120"],
        ["A1CPl0010", "A2PCh1020", "A3PCh0130", "B1PPl1040", "C1CPl0050"],
        ["A1PCh1112", "A2CPl0031", "B1CCh0020", "B2CCh1120", "C1PCh0112", "D1PCl1012"],
        ["A1CPl0011", "A2CPh1011", "B1CPl0009"],
    ]
    tasks = {}
    for j, log in enumerate(logs):
        rows = [
            (
                s[0],
                int(s[1]),
                *["Cedar" if c == "C" else "Pine" for c in s[2:4]],
                "high" if s[4] == "h" else "low",
                int(s[5]),
                int(s[6]),
                int(s[7:]),
            )
            for s in log
        ]
        db = f"log{j}.sqlite"
        with sqlite3.connect(root / db) as con:
            con.executescript(DDL)
            con.executemany("INSERT INTO calls VALUES(?,?,?,?,?,?,?,?)", rows)
            con.executemany("INSERT INTO labels VALUES(?,?)", [("A", "bug"), ("A", "urgent"), ("B", "feature")])
            for t in cases(rows, {"A"}):
                value = t.pop("expected")
                if con.execute(t["sql"]).fetchall() != [(value,)]:
                    raise ValueError(t)
                task = tasks.setdefault(t["id"], dict(**t, fixtures=[], answers=[]))
                task["fixtures"].append(db)
                task["answers"].append(value)
        con.close()
    for t in list(tasks.values())[::2]:
        other = tasks[t["pair"] + "-1"]
        if t["answers"][0] != other["answers"][0] or t["answers"] == other["answers"]:
            raise ValueError(t["pair"])
    for mode, prefix in [("plain", ""), ("worked", GUIDE + "\n\n")]:
        with (root / f"{mode}.jsonl").open("x") as out:
            for t in tasks.values():
                prompt = prefix + RULES + "\n" + DDL + "\n" + t["question"]
                print(json.dumps({"id": t["id"], "messages": [{"role": "user", "content": prompt}]}), file=out)
    (root / "tasks.json").write_text(json.dumps(list(tasks.values()), indent=2) + "\n")
    return list(tasks.values())


if __name__ == "__main__":
    import sys

    build(Path(sys.argv[1]))
