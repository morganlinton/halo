"""Build a fixed, hand-counted development challenge for retail SQL."""

import argparse
import random
import sqlite3
from pathlib import Path

from .evaluate import reference
from .generate import dump_rows

SCHEMA = """
CREATE TABLE receipts(id INTEGER PRIMARY KEY, customer TEXT NOT NULL, sold_on TEXT NOT NULL);
CREATE TABLE lines(receipt INTEGER REFERENCES receipts(id), product TEXT NOT NULL, cents INTEGER NOT NULL);
CREATE TABLE refunds(receipt INTEGER REFERENCES receipts(id), issued_on TEXT NOT NULL, cents INTEGER NOT NULL);
""".strip()
NOTES = (
    " Each line records its full selling price in cents. Product names are lowercase. "
    "Each refund row is a separate payment for its receipt. Identical rows can be genuine separate events. "
    "The receipt history includes dates outside April."
)
APRIL = "sold_on >= '2023-04-01' AND sold_on < '2023-05-01'"
BOOTS = "EXISTS (SELECT 1 FROM lines b WHERE b.receipt=r.id AND b.product='boots')"
DAYS = f"""WITH days AS (SELECT customer,sold_on,SUM(cents) AS spend FROM receipts r
 JOIN lines l ON l.receipt=r.id WHERE {APRIL} GROUP BY customer,sold_on) """
FIRST = f"SELECT COUNT(DISTINCT r.customer) FROM receipts r WHERE {APRIL} AND {BOOTS} AND NOT EXISTS "
REFUNDS = f"SELECT COALESCE(SUM(f.cents),0) FROM receipts r JOIN refunds f ON f.receipt=r.id WHERE {BOOTS} AND "
PAIRS = {
    "basket_value": (
        (
            "For April 2023 receipts containing boots, how many cents were spent on all items on those receipts?",
            f"SELECT COALESCE(SUM(l.cents),0) FROM receipts r JOIN lines l ON l.receipt=r.id WHERE {APRIL} AND {BOOTS}",
        ),
        (
            "For April 2023 receipts containing boots, how many cents were spent on boots on those receipts?",
            f"SELECT COALESCE(SUM(l.cents),0) FROM receipts r JOIN lines l ON l.receipt=r.id WHERE {APRIL} AND l.product='boots'",
        ),
    ),
    "first_day": (
        (
            "How many customers bought boots on their first-ever shopping day, with that day in April 2023? "
            "Count a customer once if any receipt that day qualifies.",
            FIRST + "(SELECT 1 FROM receipts p WHERE p.customer=r.customer AND p.sold_on<r.sold_on)",
        ),
        (
            "How many customers bought boots on their first-ever boots shopping day, with that day in April 2023? "
            "Count a customer once if any receipt that day qualifies.",
            FIRST + "(SELECT 1 FROM receipts p JOIN lines l ON l.receipt=p.id "
            "WHERE p.customer=r.customer AND p.sold_on<r.sold_on AND l.product='boots')",
        ),
    ),
    "daily_spend": (
        (
            "What was the average spending in cents per shopping day in April 2023, giving each shopper equal weight? "
            "Combine same-day receipts per shopper, include only days they shopped, and round only the final answer to the nearest cent.",
            DAYS
            + "SELECT ROUND(AVG(per_customer)) FROM (SELECT AVG(spend) AS per_customer FROM days GROUP BY customer)",
        ),
        (
            "What was the average spending in cents per shopping day in April 2023, giving each shopper-day equal weight? "
            "Combine same-day receipts per shopper, include only days they shopped, and round only the final answer to the nearest cent.",
            DAYS + "SELECT ROUND(AVG(spend)) FROM days",
        ),
    ),
    "refund_value": (
        (
            "For receipts containing boots, total all refund payments in cents. Include a payment if the receipt "
            "was issued in April 2023, regardless of the payment date.",
            REFUNDS + APRIL,
        ),
        (
            "For receipts containing boots, total all refund payments in cents. Include a payment if the refund "
            "was issued in April 2023, regardless of the receipt date.",
            REFUNDS + "f.issued_on >= '2023-04-01' AND f.issued_on < '2023-05-01'",
        ),
    ),
}
# Each receipt has one or more lines. These totals were counted from the records before model inference.
FIXTURES = {
    "coincident": (
        [(1, "Ada", "2023-04-01", [("boots", 4000)])],
        [(1, "2023-04-03", 1000)],
        [4000, 4000, 1, 1, 4000, 4000, 1000, 1000],
    ),
    "boundary": (
        [
            (10, "Ada", "2023-03-31", [("scarf", 1000)]),
            (11, "Ada", "2023-04-01", [("boots", 4000), ("boots", 4000), ("scarf", 1200)]),
            (12, "Ada", "2023-04-01", [("hat", 800)]),
            (13, "Ada", "2023-04-03", [("scarf", 2000)]),
            (21, "Ben", "2023-04-08", [("scarf", 1000)]),
            (22, "Ben", "2023-04-08", [("boots", 4000)]),
            (31, "Cy", "2023-04-05", [("boots", 4000), ("hat", 1000)]),
            (32, "Cy", "2023-05-01", [("boots", 4000)]),
            (40, "Dee", "2023-03-30", [("boots", 4000)]),
        ],
        [
            (40, "2023-04-01", 500),
            (11, "2023-04-04", 1200),
            (11, "2023-04-04", 1200),
            (11, "2023-05-01", 700),
            (21, "2023-04-09", 80),
            (31, "2023-05-05", 500),
        ],
        [18200, 16000, 2, 3, 5333, 5500, 3600, 2900],
    ),
    "empty_april": (
        [(1, "Ada", "2023-03-01", [("boots", 4000)])],
        [(1, "2023-03-02", 1000)],
        [0, 0, 0, 0, None, None, 0, 0],
    ),
}


def build(root):
    root.mkdir(parents=True, exist_ok=False)
    tasks = []
    for topic, twins in PAIRS.items():
        for side, (question, sql) in enumerate(twins):
            denominator = "none (total or count)"
            if topic == "daily_spend":
                denominator = ("equal shoppers, after averaging each shopper's days", "equal shopper-days")[side]
            basis = "refund date" if topic == "refund_value" and side else "purchase date"
            tasks.append(
                {
                    "id": f"hard-{topic}-{side}",
                    "pair": topic,
                    "topic": topic,
                    "question": question,
                    "contract": {
                        "metric": question,
                        "denominator": denominator,
                        "date_basis": basis,
                        "start_inclusive": "2023-04-01",
                        "end_exclusive": "2023-05-01",
                        "ties": "include all receipts on the same day",
                        "empty": None if topic == "daily_spend" else 0,
                    },
                    "schema": SCHEMA + NOTES,
                    "fixtures": [f"{name}.sqlite" for name in FIXTURES],
                    "sql": sql,
                    "slot": None,
                    "ordered": False,
                    "group": "hard-april",
                }
            )
    rng = random.Random(41)
    for name, (receipts, refunds, expected) in FIXTURES.items():
        path = root / f"{name}.sqlite"
        conn = sqlite3.connect(path)
        try:
            conn.executescript(SCHEMA)
            shuffled = rng.sample(receipts, len(receipts))
            conn.executemany("INSERT INTO receipts VALUES (?,?,?)", [r[:3] for r in shuffled])
            conn.executemany("INSERT INTO lines VALUES (?,?,?)", [(r[0], *line) for r in shuffled for line in r[3]])
            conn.executemany("INSERT INTO refunds VALUES (?,?,?)", refunds)
            conn.commit()
        finally:
            conn.close()
        values = [reference(path, t["sql"])["rows"] for t in tasks]
        if values != [[[v]] for v in expected]:
            raise ValueError(f"{name}: {values} differs from hand-counted totals {expected}")
        for i in range(0, len(tasks), 2):
            should_agree = name != "boundary"
            if (values[i] == values[i + 1]) != should_agree:
                raise ValueError(f"{name}: unexpected agreement for {tasks[i]['pair']}")
    dump_rows(root / "dev.jsonl", tasks)
    (root / "seed.txt").write_text("41\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_directory", type=Path)
    build(parser.parse_args().new_directory)
