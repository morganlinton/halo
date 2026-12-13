"""Generate retail fixtures, audit the contrast in each pair, and export ordinary chat SFT data."""

import argparse
import calendar
import json
import random
import sqlite3
import sys
import tempfile
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

from .questions import CLARIFICATIONS, FAMILIES, SLICES, messages


def dump_rows(path, rows):
    with path.open("w") as stream:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False), file=stream)


def schema(split, variant):
    if split == "train":
        header, lines = (("orders", "items"), ("sales", "details"))[variant % 2]
        ddl = f"CREATE TABLE {header}(id INTEGER PRIMARY KEY, placed TEXT, returned TEXT, shipped INTEGER);"
        source = f"SELECT id, placed, returned, shipped FROM {header}"
        if header == "sales":
            ddl = (
                "CREATE TABLE sales(id INTEGER PRIMARY KEY, placed TEXT, returned TEXT);\n"
                "CREATE TABLE dispatch(sale INTEGER PRIMARY KEY REFERENCES sales(id));"
            )
            source = (
                "SELECT h.id, h.placed, h.returned, d.sale IS NOT NULL AS shipped "
                "FROM sales h LEFT JOIN dispatch d ON h.id=d.sale"
            )
    elif split == "dev":
        header, lines = "receipts", "basket"
        ddl = (
            "CREATE TABLE receipts(id INTEGER PRIMARY KEY, sold_on TEXT, dispatched INTEGER);\n"
            "CREATE TABLE refunds(receipt INTEGER PRIMARY KEY REFERENCES receipts(id), refund_on TEXT);"
        )
        source = (
            "SELECT h.id, sold_on AS placed, refund_on AS returned, dispatched AS shipped "
            "FROM receipts h LEFT JOIN refunds r ON r.receipt=h.id"
        )
    else:
        header, lines = "transactions", "positions"
        ddl = (
            "CREATE TABLE transactions(id INTEGER PRIMARY KEY, sent INTEGER);\n"
            "CREATE TABLE events(sale INTEGER REFERENCES transactions(id), kind TEXT, day TEXT, "
            "PRIMARY KEY(sale,kind));"
        )
        source = (
            "SELECT h.id, p.day AS placed, r.day AS returned, h.sent AS shipped "
            "FROM transactions h JOIN events p ON p.sale=h.id AND p.kind='purchase' "
            "LEFT JOIN events r ON r.sale=h.id AND r.kind='return'"
        )
    ddl += f"\nCREATE TABLE {lines}(sale INTEGER REFERENCES {header}(id), product TEXT);"
    notes = (
        " One row per item line, including repeated products. Shipping flag is 1 when shipped. "
        "Returned orders always shipped."
    )
    if header == "sales":
        notes = " One row per item line. A dispatch record means the sale shipped. Returned orders always shipped."
    if split == "test":
        notes += " Every sale has a 'purchase' event and at most one 'return' event."
    return header, lines, ddl, source, ddl + "\n" + notes


def populate(conn, split, header, lines, orders):
    for key, placed, returned, shipped, products in orders:
        if header == "sales":
            conn.execute("INSERT INTO sales VALUES(?,?,?)", (key, placed, returned))
            if shipped:
                conn.execute("INSERT INTO dispatch VALUES(?)", (key,))
        elif split == "train":
            conn.execute(f"INSERT INTO {header} VALUES(?,?,?,?)", (key, placed, returned, shipped))
        elif split == "dev":
            conn.execute("INSERT INTO receipts VALUES(?,?,?)", (key, placed, shipped))
            if returned:
                conn.execute("INSERT INTO refunds VALUES(?,?)", (key, returned))
        else:
            conn.execute("INSERT INTO transactions VALUES(?,?)", (key, shipped))
            conn.execute("INSERT INTO events VALUES(?,'purchase',?)", (key, placed))
            if returned:
                conn.execute("INSERT INTO events VALUES(?,'return',?)", (key, returned))
        conn.executemany(f"INSERT INTO {lines} VALUES(?,?)", [(key, p) for p in products])


def gold(source, lines, sku, start, end):
    base = f"WITH sales_cohort AS ({source}) "
    placed = f"placed >= '{start}' AND placed < '{end}'"
    returned = f"returned >= '{start}' AND returned < '{end}'"
    order_from = " FROM sales_cohort WHERE "
    item_from = f" FROM sales_cohort JOIN {lines} ON sale=id WHERE {placed} AND product='{sku}'"
    rate = base + "SELECT 1.0 * COUNT(returned) / NULLIF(COUNT(*), 0)" + order_from + placed
    return [
        base + "SELECT COUNT(*)" + order_from + placed + " AND returned IS NOT NULL",
        base + "SELECT COUNT(*)" + order_from + returned,
        base + "SELECT COUNT(DISTINCT id)" + item_from,
        base + "SELECT COUNT(*)" + item_from,
        rate,
        rate + " AND shipped=1",
    ]


def fixture_orders(rng, sku, start, end):
    previous = (start - timedelta(days=1)).isoformat()
    opening, closing = start.isoformat(), end.isoformat()
    inside = (start + timedelta(days=rng.randrange(1, 20))).isoformat()
    n = rng.randint(1, 3)
    simple = [(i, opening, inside, 1, [sku]) for i in range(1, n + 1)]
    boundary = simple + [
        (10, previous, opening, 1, [sku]),
        (11, inside, None, 0, [sku] * rng.randint(2, 4)),
        (12, closing, None, 1, [sku]),
        (13, inside, None, 1, ["scarf"]),
        (14, previous, closing, 1, ["scarf"]),
    ]
    return {"coincident": simple, "boundary": boundary, "empty_window": [(20, closing, None, 1, [sku])]}


def expected(orders, start, end, sku):
    cohort = [row for row in orders if start <= row[1] < end]
    numerator = sum(row[2] is not None for row in cohort)
    shipped = sum(row[3] for row in cohort)
    return [
        numerator,
        sum(bool(r[2]) and start <= r[2] < end for r in orders),
        sum(sku in r[4] for r in cohort),
        sum(r[4].count(sku) for r in cohort),
        numerator / len(cohort) if cohort else None,
        numerator / shipped if shipped else None,
    ]


def make_case(root, split, index, rng, start):
    uid = f"{split}-{index:03d}"
    directory = root / split / uid
    directory.mkdir(parents=True)
    sku = rng.choice(("hoodie", "hat", "boots", "bag"))
    end = start + timedelta(days=calendar.monthrange(start.year, start.month)[1])
    month = start.strftime("%B %Y")
    header, lines, ddl, source, schema_text = schema(split, index)
    sql = gold(source, lines, sku, start, end)
    fixtures, answers = [], []
    for name, rows in fixture_orders(rng, sku, start, end).items():
        path = directory / (name + ".sqlite")
        with sqlite3.connect(path) as conn:
            conn.executescript(ddl)
            populate(conn, split, header, lines, rows)
            values = [conn.execute(query).fetchone()[0] for query in sql]
        conn.close()
        if values != expected(rows, str(start), str(end), sku):
            raise ValueError(f"{uid}/{name}: SQL disagrees with independent row counts")
        answers.append(values)
        fixtures.append(str(path.relative_to(root)))
    tasks = []
    stems = FAMILIES[split]
    grains = (
        "distinct returned orders",
        "distinct returned orders",
        "distinct orders containing product",
        "matching item rows",
        "eventually returned orders / all placed orders",
        "eventually returned orders / shipped orders placed in window",
    )
    for kind, topic in enumerate(SLICES):
        stem, choices = stems[kind]
        left = 2 * kind
        if answers[0][left] != answers[0][left + 1] or answers[1][left] == answers[1][left + 1]:
            raise ValueError(f"{uid}/{topic}: twins must agree on coincident and diverge on boundary")
        for side, choice in enumerate(choices):
            k = left + side
            contract = {
                "metric": grains[k],
                "denominator": (
                    "all placed orders" if k == 4 else "shipped orders placed in window" if k == 5 else "none (count)"
                ),
                "date_basis": "return" if k == 1 else "purchase",
                "start_inclusive": str(start),
                "end_exclusive": str(end),
                "product": sku if kind == 1 else None,
                "ties": "N/A (single scalar)",
                "empty": None if kind == 2 else 0,
            }
            tasks.append(
                {
                    "id": f"{uid}-{topic}-{side}",
                    "pair": f"{uid}-{topic}",
                    "topic": topic,
                    "question": stem.format(month=month, choice=choice, sku=sku),
                    "contract": contract,
                    "sql": sql[k],
                    "slot": None,
                }
            )
    for index, slot in enumerate(CLARIFICATIONS):
        tasks.append(
            {
                "id": f"{uid}-{slot}",
                "pair": None,
                "topic": "ambiguity",
                "question": stems[3 + index].format(month=month),
                "contract": None,
                "sql": None,
                "slot": slot,
            }
        )
    for task in tasks:
        task.update(
            schema=schema_text,
            fixtures=fixtures,
            ordered=False,
            schema_family=header,
            template_family=f"{split}-{task['topic']}",
            group=uid,
        )
    return tasks


def export_training(root, tasks, rng):
    paired, vanilla = [], []
    groups = defaultdict(list)
    for task in tasks:
        groups[task["pair"] or task["id"]].append(task)
    for group in groups.values():
        rng.shuffle(group)
        conversation = []
        for task in group:
            turns = messages(task)
            answer = task["sql"] or CLARIFICATIONS[task["slot"]]
            turns.append({"role": "assistant", "content": answer})
            vanilla.append({"messages": turns})
            conversation.extend(turns)
        paired.append({"messages": conversation})
    for name, rows in (("vanilla", vanilla), ("paired", paired)):
        rng.shuffle(rows)
        dump_rows(root / f"{name}.jsonl", rows)


def generate(destination, seed=41, train_cases=48, dev_cases=4, test_cases=8):
    if destination.exists():
        raise FileExistsError(f"Choose a new output directory: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as stage:
        root = Path(stage) / "corpus"
        for split, count in (("train", train_cases), ("dev", dev_cases), ("test", test_cases)):
            if not 1 <= count <= 120:
                raise ValueError("Each split supports 1 to 120 distinct months")
            rng = random.Random(f"{seed}/{split}")
            months = rng.sample(range(120), count)
            tasks = []
            for i, m in enumerate(months):
                tasks.extend(
                    make_case(
                        root,
                        split,
                        i,
                        rng,
                        date({"train": 2000, "dev": 2020, "test": 2010}[split] + m // 12, 1 + m % 12, 1),
                    )
                )
            dump_rows(root / f"{split}.jsonl", tasks)
            if split == "train":
                export_training(root, tasks, rng)
        (root / "seed.txt").write_text(str(seed) + "\n")
        root.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--seed", type=int, default=41)
    args = parser.parse_args()
    generate(args.out, args.seed)
    sys.stdout.write(
        f"Built {args.out}: train 384, dev 32, sealed test 64 questions; all fixture checks passed." + "\n"
    )
