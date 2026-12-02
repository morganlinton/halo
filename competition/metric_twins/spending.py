"""Generate the spending-only SFT ablation and its held-out evaluation stores."""

import argparse
import hashlib
import json
import random
import sqlite3
import sys
import tempfile
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

from .evaluate import reference
from .generate import dump_rows, export_training

# Each layout declares the public schema, a load from temporary synthetic records, and a
# projection of line revenue. An entry in product_totals represents a product subtotal.
LAYOUTS = {
    "register": (
        "CREATE TABLE slips(id INTEGER PRIMARY KEY, sold_on TEXT); "
        "CREATE TABLE entries(slip INTEGER REFERENCES slips, item TEXT, line_cents INTEGER);",
        "INSERT INTO slips SELECT DISTINCT ticket,day FROM src; "
        "INSERT INTO entries SELECT ticket,product,units*price FROM src;",
        "SELECT id AS ticket,sold_on AS day,item AS product,line_cents AS cents FROM slips JOIN entries ON slip=id",
    ),
    "flat": (
        "CREATE TABLE till_rows(sale_no INTEGER, purchased TEXT, sku TEXT, quantity INTEGER, unit_cents INTEGER);",
        "INSERT INTO till_rows SELECT * FROM src;",
        "SELECT sale_no AS ticket,purchased AS day,sku AS product,quantity*unit_cents AS cents FROM till_rows",
    ),
    "catalog": (
        "CREATE TABLE stock(code INTEGER PRIMARY KEY, name TEXT); "
        "CREATE TABLE purchases(id INTEGER PRIMARY KEY, booked TEXT); "
        "CREATE TABLE scans(purchase INTEGER REFERENCES purchases, stock_code INTEGER REFERENCES stock, amount_cents INTEGER);",
        "INSERT INTO stock(name) SELECT DISTINCT product FROM src ORDER BY product; "
        "INSERT INTO purchases SELECT DISTINCT ticket,day FROM src; "
        "INSERT INTO scans SELECT ticket,code,units*price FROM src JOIN stock ON name=product;",
        "SELECT id AS ticket,booked AS day,name AS product,amount_cents AS cents FROM purchases "
        "JOIN scans ON purchase=id JOIN stock ON code=stock_code",
    ),
    "calendar": (
        "CREATE TABLE trading_days(day_key INTEGER PRIMARY KEY, calendar_date TEXT); "
        "CREATE TABLE journal(basket_no INTEGER, day_key INTEGER REFERENCES trading_days, article TEXT, pieces INTEGER, price_each_cents INTEGER);",
        "INSERT INTO trading_days(calendar_date) SELECT DISTINCT day FROM src ORDER BY day; "
        "INSERT INTO journal SELECT ticket,day_key,product,units,price FROM src JOIN trading_days ON calendar_date=day;",
        "SELECT basket_no AS ticket,calendar_date AS day,article AS product,pieces*price_each_cents AS cents "
        "FROM journal JOIN trading_days USING(day_key)",
    ),
    "product_totals": (
        "CREATE TABLE checkouts(check_no INTEGER PRIMARY KEY, closed_on TEXT, total_cents INTEGER); "
        "CREATE TABLE product_totals(check_no INTEGER REFERENCES checkouts, product_name TEXT, subtotal_cents INTEGER, "
        "PRIMARY KEY(check_no,product_name));",
        "INSERT INTO checkouts SELECT ticket,day,SUM(units*price) FROM src GROUP BY ticket,day; "
        "INSERT INTO product_totals SELECT ticket,product,SUM(units*price) FROM src GROUP BY ticket,product;",
        "SELECT check_no AS ticket,closed_on AS day,product_name AS product,subtotal_cents AS cents "
        "FROM checkouts JOIN product_totals USING(check_no)",
    ),
}
# The substitutions within each stem define the two meanings. One stem lives in one split.
WORDING = {
    "train": (
        ("In {month}, what was spent on {scope}?", ("{item} alone", "everything in purchases containing {item}")),
        ("For {month}, add up {scope}.", ("the line amounts for {item}", "the entire checks that included {item}")),
        ("Looking at {month}, report sales of {scope}.", ("just {item}", "all goods in baskets with {item}")),
        ("Give me the {month} takings from {scope}.", ("units of {item}", "complete transactions featuring {item}")),
    ),
    "dev": (
        (
            "Pull the {month} till figure: {scope}.",
            (
                "revenue attributable to {item}",
                "revenue on qualifying tickets, where a ticket qualifies by including {item}",
            ),
        ),
        (
            "For the {month} recap, calculate {scope}.",
            (
                "what shoppers paid for {item} alone",
                "what shoppers paid at checkout when their basket included {item}",
            ),
        ),
    ),
    "test": (
        (
            "Finance is closing {month}. What amount should be posted for {scope}?",
            ("merchandise tagged {item}", "complete sales in which {item} appeared"),
        ),
        (
            "Use purchases dated in {month}. How many cents would the ledger show if we kept {scope}?",
            ("only the {item} merchandise", "every purchase in full whenever it included {item}"),
        ),
        (
            "Prepare the {month} category review for {item}. What amount came from {scope}?",
            ("the category itself", "the whole basket on visits that bought the category"),
        ),
    ),
}
# Reserve distinct date ranges, products and physical table layouts before building any rows.
SPLITS = {
    "train": (72, 1990, ("register", "flat"), ("shirts", "mugs", "pens", "towels", "candles", "pillows")),
    "dev": (8, 2008, ("catalog",), ("aprons", "vases", "combs", "blankets")),
    "test": (
        24,
        2030,
        ("calendar", "product_totals"),
        ("lanterns", "rulers", "trays", "cushions", "ladles", "platters"),
    ),
}
FIXTURES = ("coincident", "mixed", "cutoff", "no_target")
NOTES = " Each purchase ID belongs to a single checkout on one date. An item name denotes one product category. All dates are ISO calendar dates. Report integer cents, including 0 when nothing qualifies."


def records(rng, start, stop, item, other):
    a, b, c = rng.sample(range(75, 1800), 3)
    ids = rng.sample(range(10, 999), 5)
    opening, last = start.isoformat(), (stop - timedelta(days=1)).isoformat()
    single = [(ids[0], opening, item, 2, a), (ids[1], last, other, 1, b)]
    mixed = single + [
        (ids[0], opening, item, 2, a),
        (ids[0], opening, other, 1, b),
        (ids[2], last, item, 1, c),
        (ids[2], last, other, 1, b),
    ]
    # Vary the number of sales, purchase dates and item mix independently of the question.
    for ticket in rng.sample(range(1000, 2000), rng.randint(2, 7)):
        day = (start + timedelta(days=rng.randrange((stop - start).days))).isoformat()
        for _ in range(rng.randint(1, 5)):
            mixed.append((ticket, day, rng.choice((item, other)), rng.randint(1, 4), rng.randint(50, 2800)))
    cutoff = [
        (ids[0], (start - timedelta(days=1)).isoformat(), item, 3, b),
        (ids[1], opening, item, 1, a),
        (ids[1], opening, other, 2, c),
        (ids[2], last, item, 1, a),
        (ids[2], last, other, 2, c),
        (ids[3], stop.isoformat(), item, 4, b),
    ]
    none = [(ids[0], opening, other, 2, b), (ids[1], stop.isoformat(), item, 1, a)]
    return (single, mixed, cutoff, none)


def store_case(root, split, idx, rng, *, splits=SPLITS, wording_sets=WORDING, layout_specs=LAYOUTS, tag=""):
    _, year, layouts, products = splits[split]
    layout = layouts[idx % len(layouts)]
    wording = (idx // len(layouts)) % len(wording_sets[split])
    start = date(year + idx // 12, idx % 12 + 1, 1)
    stop = (start + timedelta(days=32)).replace(day=1)
    item, other = rng.sample(products, 2)
    stem, scopes = wording_sets[split][wording]
    ddl, load, projection = layout_specs[layout]
    prefix = (
        f"WITH period AS ({projection}) SELECT COALESCE(SUM(cents),0) FROM period "
        f"WHERE day >= '{start}' AND day < '{stop}' AND "
    )
    queries = [prefix + f"product='{item}'", prefix + f"ticket IN (SELECT ticket FROM period WHERE product='{item}')"]
    group = f"{tag}{split}-{idx:03d}"
    folder = root / split / group
    folder.mkdir(parents=True)
    fixtures = []
    for name, rows in zip(FIXTURES, records(rng, start, stop, item, other), strict=True):
        db = folder / f"{name}.sqlite"
        fixtures.append(db.relative_to(root).as_posix())
        with closing(sqlite3.connect(db)) as con:
            con.executescript(ddl + " CREATE TEMP TABLE src(ticket,day,product,units,price);")
            con.executemany("INSERT INTO src VALUES (?,?,?,?,?)", rng.sample(rows, len(rows)))
            con.executescript(load)
        period = [row for row in rows if str(start) <= row[1] < str(stop)]
        tickets = {row[0] for row in period if row[2] == item}
        expected = [
            sum(n * p for _, _, sku, n, p in period if sku == item),
            sum(n * p for t, _, _, n, p in period if t in tickets),
        ]
        if [reference(db, sql)["rows"] for sql in queries] != [[[v]] for v in expected]:
            raise ValueError(f"SQL disagrees with source records in {group}/{name}")
        if (expected[0] == expected[1]) != (name in ("coincident", "no_target")):
            raise ValueError(f"Missing planned contrast in {group}/{name}")
    tasks = []
    for side, (scope, sql) in enumerate(zip(scopes, queries, strict=True)):
        metric = ("target item revenue", "whole purchase revenue on qualifying purchases")[side]
        question = stem.format(month=start.strftime("%B %Y"), scope=scope.format(item=item), item=item)
        tasks.append(
            {
                "id": f"{group}-{side}",
                "group": group,
                "pair": group,
                "topic": "spending",
                "slot": None,
                "ordered": False,
                "schema_family": layout,
                "template_family": f"{tag}{split}-{wording}",
                "schema": ddl + NOTES,
                "question": question,
                "sql": sql,
                "fixtures": fixtures,
                "contract": {
                    "metric": metric,
                    "product": item,
                    "unit": "integer cents",
                    "denominator": "none (sum)",
                    "date_basis": "purchase",
                    "start_inclusive": str(start),
                    "end_exclusive": str(stop),
                    "ties": "include repeated lines and equal-priced purchases",
                    "empty": 0,
                },
            }
        )
    return tasks


def fingerprint(root, split):
    """Hash exact task text plus logical SQLite contents, independent of binary page formats."""
    digest = hashlib.sha256()
    digest.update((root / f"{split}.jsonl").read_bytes())
    for path in sorted((root / split).rglob("*.sqlite")):
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
            dump = "\n".join(conn.iterdump())
        digest.update(json.dumps([path.relative_to(root).as_posix(), dump]).encode())
    return digest.hexdigest()


def verify(root):
    frozen = json.loads((Path(__file__).with_name("spending_v1") / "fingerprints.json").read_text())
    hashes = {split: fingerprint(root, split) for split in SPLITS}
    for arm in ("paired", "vanilla"):
        hashes[arm] = hashlib.sha256((root / f"{arm}.jsonl").read_bytes()).hexdigest()
    changed = [name for name, value in frozen.items() if hashes.get(name) != value]
    if changed or (root / "seed.txt").read_text().strip() != "41":
        raise ValueError(f"Frozen spending corpus differs: {changed} (expected seed 41)")
    return hashes


def generate(destination):
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    seed = 41
    with tempfile.TemporaryDirectory(dir=destination.parent) as scratch:
        root = Path(scratch) / "corpus"
        for split, (count, _, _, _) in SPLITS.items():
            rng = random.Random(f"spending-v1/{seed}/{split}")
            tasks = [t for i in range(count) for t in store_case(root, split, i, rng)]
            dump_rows(root / f"{split}.jsonl", tasks)
            if split == "train":
                export_training(root, tasks, rng)
        (root / "seed.txt").write_text(f"{seed}\n")
        hashes = verify(root)
        (root / "fingerprints.json").write_text(json.dumps(hashes, indent=2) + "\n")
        root.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--verify", action="store_true", help="Check an existing corpus against the frozen record.")
    args = parser.parse_args()
    if args.verify:
        verify(args.directory)
    else:
        generate(args.directory)
    sys.stdout.write("Verified 72 training, 8 development and 24 sealed spending pairs; four fixtures per pair.\n")
