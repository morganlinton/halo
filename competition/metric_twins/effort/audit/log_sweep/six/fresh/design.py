"""New schemas, wording and log tests for two frozen models."""

import itertools
import random
import sqlite3
from collections import defaultdict
from contextlib import closing

from ...run import STATES, w
from ..design import SIX, history

DDL = {
    "receipt": """CREATE TABLE traces(space TEXT, engine TEXT, effort TEXT, ticket TEXT, ordinal INTEGER, outcome TEXT, reviewed TEXT, cents INTEGER);""",
    "split": """CREATE TABLE assignments(team TEXT, slot INTEGER, solver TEXT, depth TEXT, PRIMARY KEY(team,slot));
CREATE TABLE events(team TEXT, slot INTEGER, issue TEXT, turn INTEGER, result TEXT, decision TEXT, fee INTEGER, FOREIGN KEY(team,slot) REFERENCES assignments(team,slot));""",
}
TEXT = [
    ("Count fixes that cleared CI on the opening run.", "How many issues were green straight away?"),
    ("Count fixes that cleared CI by the end of their run history.", "How many issues ever went green?"),
    (
        "Count issues with a passing patch even if the maintainer declined it.",
        "How many issues made it through CI, ignoring the review decision?",
    ),
    ("Count issues with a patch the maintainer took.", "How many issues got merged?"),
    (
        "Divide the full bill, failures included, by the number of issues that cleared CI.",
        "How many cents per green issue if we spread all spending across those issues?",
    ),
    (
        "Divide the bill for passing runs alone by the number of issues that cleared CI.",
        "How many cents per green issue if we charge only green attempts?",
    ),
    ("What share of billed runs passed CI?", "Pick an attempt uniformly. What is the chance it went green?"),
    (
        "What share of attempted issues passed CI at least once?",
        "Pick a worked issue uniformly. What is the chance it ever went green?",
    ),
    (
        "Count issues that first passed after the opening run.",
        "How many issues needed another try and eventually went green?",
    ),
    (
        "Count issues that first passed after the opening run and got merged.",
        "How many issues needed another try and eventually got merged?",
    ),
    (
        "Of issues that passed CI, what fraction got merged?",
        "How often did maintainers take a patch among issues with a green run?",
    ),
    (
        "Of all attempted issues, what fraction got merged?",
        "How often did maintainers take a patch among issues we worked on?",
    ),
    ("What was the mean bill in cents for an opening run?", "Average the first invoice per issue, in cents."),
    (
        "What was the mean bill in cents per run after the opener?",
        "Average the individual invoices for repeat attempts only, in cents.",
    ),
    (
        "Divide spending on failed runs by the count of merged issues.",
        "How many cents per merge if we allocate only red CI bills?",
    ),
    (
        "Divide spending on unmerged runs, including rejected passes, by the count of merged issues.",
        "How many cents per merge if we allocate every bill except those for merged patches?",
    ),
]
RULE = """Write one read-only SQLite query. Return SQL only. For repository zephyr-1 output model, effort and the requested value in that order. Include every observed setting, even with no successes. Return counts as integers and round other values to four decimals. Return NULL for a zero denominator. Row order is immaterial. A row of attempt data is one billed run. For each repository, model, effort and issue, attempts start at 1 and stop on passing CI or after three runs. The same issue can appear under different settings. CI is 'green' on a pass and 'red' otherwise. Review is 'merged' or 'rejected' on a pass and NULL on failure. Costs are positive integer cents."""
HINT = {
    "receipt": "space identifies the repository. engine is the model, ordinal the attempt number, outcome the CI result and reviewed the review decision.",
    "split": "team identifies the repository. Slots are local to a team. solver is the model, depth the effort, turn the attempt number, result the CI outcome, decision the review and fee the cost.",
}


def prompts():
    return [
        {
            "id": f"{layout}/{i}/{j}",
            "messages": [{"role": "user", "content": "\n\n".join((RULE, DDL[layout], HINT[layout], q))}],
        }
        for layout in DDL
        for i, pair in enumerate(TEXT)
        for j, q in enumerate(pair)
    ]


def write(path, layout, rows):
    with closing(sqlite3.connect(path)) as db:
        db.executescript(DDL[layout])
        slots = defaultdict(dict)
        for r, m, e, k, n, ok, yes, c in rows:
            end = (k, n, "green" if ok else "red", ("merged" if yes else "rejected") if ok else None, c)
            if layout == "receipt":
                db.execute("INSERT INTO traces VALUES(?,?,?,?,?,?,?,?)", (r, m, e, *end))
            else:
                if (m, e) not in slots[r]:
                    slots[r][m, e] = len(slots[r]) + 1
                    db.execute("INSERT INTO assignments VALUES(?,?,?,?)", (r, slots[r][m, e], m, e))
                db.execute("INSERT INTO events VALUES(?,?,?,?,?,?,?)", (r, slots[r][m, e], *end))
        db.commit()


def answers(rows):
    groups = defaultdict(list)
    for r, m, e, *v in rows:
        if r == "zephyr-1":
            groups[m, e].append(v)
    out = [[] for _ in TEXT]
    for (m, e), runs in sorted(groups.items()):
        n = len({v[0] for v in runs})
        g = sum(v[2] for v in runs)
        a = sum(v[3] for v in runs)
        first = sum(v[1] == 1 and v[2] for v in runs)

        def bill(pred, group=runs):
            return sum(v[4] for v in group if pred(v))

        d = w.ratio
        values = [
            first,
            g,
            g,
            a,
            d(bill(lambda _: True), g),
            d(bill(lambda v: v[2]), g),
            d(g, len(runs)),
            d(g, n),
            g - first,
            sum(v[1] > 1 and v[3] for v in runs),
            d(a, g),
            d(a, n),
            d(bill(lambda v: v[1] == 1), n),
            d(bill(lambda v: v[1] > 1), len(runs) - n),
            d(bill(lambda v: not v[2]), a),
            d(bill(lambda v: not v[3]), a),
        ]
        for target, x in zip(out, values, strict=True):
            target.append([m, e, x])
    return out


def reference_sql(layout, i):
    source = (
        "traces"
        if layout == "receipt"
        else "(SELECT team AS space, solver AS engine,depth AS effort,issue AS ticket,turn AS ordinal,result AS outcome,decision AS reviewed,fee AS cents FROM events JOIN assignments USING(team,slot))"
    )
    g = "SUM(outcome='green')"
    a = "SUM(CASE WHEN reviewed='merged' THEN 1 ELSE 0 END)"
    n = "COUNT(DISTINCT ticket)"

    def ratio(x, y):
        return f"ROUND(1.0*{x}/NULLIF({y},0),4)"

    expressions = [
        "SUM(ordinal=1 AND outcome='green')",
        g,
        g,
        a,
        ratio("SUM(cents)", g),
        ratio("SUM(cents*(outcome='green'))", g),
        ratio(g, "COUNT(*)"),
        ratio(g, n),
        "SUM(ordinal>1 AND outcome='green')",
        "COUNT(CASE WHEN ordinal>1 AND reviewed='merged' THEN 1 END)",
        ratio(a, g),
        ratio(a, n),
        "ROUND(AVG(CASE WHEN ordinal=1 THEN cents END),4)",
        "ROUND(AVG(CASE WHEN ordinal>1 THEN cents END),4)",
        ratio("SUM(cents*(outcome='red'))", a),
        ratio("SUM(CASE WHEN reviewed='merged' THEN 0 ELSE cents END)", a),
    ]
    return f"SELECT engine,effort,{expressions[i]} FROM {source} WHERE space='zephyr-1' GROUP BY engine,effort"


def sample(index, small):
    rng = random.Random(f"prospect/v1/{small}/{index}")
    rows = []
    for r in ("zephyr-1", "zephyr-1-archive"):
        left = (9 if r == "zephyr-1" else 1) if small else rng.randint(12, 80)
        settings = list(itertools.product(("A", "B", "C"), ("low", "high")))
        used = defaultdict(int)
        while left:
            m, e = rng.choice(settings)
            k = str(used[m, e])
            used[m, e] += 1
            first, yes = rng.choice([s for s in STATES if (s[0] or 3) <= left])
            for j in range(1, (first or 3) + 1):
                rows.append((r, m, e, k, j, int(j == first), int(j == first and yes), rng.randint(1, 100)))
                left -= 1
    rng.shuffle(rows)
    return rows


def rank(rows):
    vectors = [tuple(v[-1] for v in g) for g in answers(rows)]
    kinds = sum(len({"missing" if x is None else "zero" if x == 0 else "nonzero" for x in v}) for v in vectors)
    return (
        sum(a != b for a, b in itertools.combinations(vectors, 2)),
        kinds,
        len({r[1] for r in rows if r[0] == "zephyr-1"}) + len({r[2] for r in rows if r[0] == "zephyr-1"}),
    )


def panels():
    pool = [sample(i, True) for i in range(128)]
    best = max(range(len(pool)), key=lambda i: rank(pool[i]))
    return [history("zephyr-1", SIX, True), *pool, *[sample(i, False) for i in range(128)]], best + 1
