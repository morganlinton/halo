"""Build matched Glimmer training sets and a disjoint spending quiz."""

import argparse
import hashlib
import json
import random
import sys
import tempfile
from pathlib import Path

from ..evaluate import reference
from ..generate import dump_rows, export_training
from ..spending import LAYOUTS, fingerprint, store_case

HERE = Path(__file__).resolve().parent
SPLITS = {
    "train": (72, 2070, ("flat", "register", "catalog"), ("covers", "badges", "beads", "buttons", "stamps", "hooks")),
    "dev": (8, 2080, ("subtotals",), ("frames", "posts", "casters", "beakers")),
    "test": (
        24,
        2090,
        ("channels", "offers"),
        ("bobbins", "latches", "dial gauges", "spools", "chalk sticks", "hinges"),
    ),
}
WORDING = {
    "train": (
        (
            "Reconcile {month} payments. Include {scope}.",
            ("only charges for {item}", "every charge on orders with {item}"),
        ),
        (
            "When customers picked up {item} in {month}, how much did they pay for {scope}?",
            ("those items", "their entire shopping trips"),
        ),
        (
            "Calculate the {month} proceeds under this rule: {scope}.",
            ("sum {item} charges", "sum all charges on checks listing {item}"),
        ),
        ("What was the {month} sales value of {scope}?", ("the {item} sold", "the baskets those {item} were sold in")),
        (
            "My {month} total should include {scope}. What is that total?",
            ("the price paid for {item} only", "the final bill on each purchase of {item}"),
        ),
        (
            "Filter {month} sales to shoppers' purchases of {item}. How much revenue is on {scope}?",
            ("the matching lines", "all lines from those same purchases"),
        ),
    ),
    "dev": (
        (
            "Build a {month} statement for {item}. What figure belongs in the {scope} box?",
            ("category revenue", "value of all associated orders"),
        ),
        (
            "How much money during {month} can be traced to {scope}?",
            ("the {item} themselves", "whole purchases that include {item}"),
        ),
    ),
    "test": (
        (
            "In the {month} books, what sum survives when the auditor keeps {scope}?",
            ("only amounts billed for {item}", "every amount billed on a sale that lists {item}"),
        ),
        (
            "The {month} counter report follows {item} through checkout. What did customers spend on {scope}?",
            ("that merchandise", "their full purchases on those occasions"),
        ),
        (
            "I am reconciling the {month} statement. Which amount belongs under “{scope}”?",
            (
                "{item} receipts, counting the item charges only",
                "full receipts associated with {item}, counting every item on them",
            ),
        ),
    ),
}
SCHEMAS = {
    **LAYOUTS,
    "subtotals": (
        "CREATE TABLE item_book(document INTEGER, recorded TEXT, category TEXT, merchandise_cents INTEGER, PRIMARY KEY(document,category));",
        "INSERT INTO item_book SELECT ticket,day,product,SUM(units*price) FROM src GROUP BY ticket,day,product;",
        "SELECT document AS ticket,recorded AS day,category AS product,merchandise_cents AS cents FROM item_book",
    ),
    "channels": (
        "CREATE TABLE web_sales(purchase_id INTEGER, paid_date TEXT, goods TEXT, line_amount_cents INTEGER); "
        "CREATE TABLE shop_sales(purchase_id INTEGER, paid_date TEXT, goods TEXT, line_amount_cents INTEGER);",
        "INSERT INTO web_sales SELECT ticket,day,product,units*price FROM src WHERE ticket % 2=1; "
        "INSERT INTO shop_sales SELECT ticket,day,product,units*price FROM src WHERE ticket % 2=0;",
        "SELECT purchase_id AS ticket,paid_date AS day,goods AS product,line_amount_cents AS cents FROM web_sales "
        "UNION ALL SELECT purchase_id,paid_date,goods,line_amount_cents FROM shop_sales",
    ),
    "offers": (
        "CREATE TABLE price_cards(card INTEGER PRIMARY KEY, merchandise TEXT, cents_per_unit INTEGER); "
        "CREATE TABLE invoices(invoice_no INTEGER PRIMARY KEY, sale_date TEXT); "
        "CREATE TABLE bill_lines(invoice_no INTEGER REFERENCES invoices, card INTEGER REFERENCES price_cards, units INTEGER);",
        "INSERT INTO price_cards(merchandise,cents_per_unit) SELECT DISTINCT product,price FROM src ORDER BY product,price; "
        "INSERT INTO invoices SELECT DISTINCT ticket,day FROM src; "
        "INSERT INTO bill_lines SELECT ticket,card,units FROM src JOIN price_cards ON merchandise=product AND cents_per_unit=price;",
        "SELECT invoice_no AS ticket,sale_date AS day,merchandise AS product,units*cents_per_unit AS cents "
        "FROM invoices JOIN bill_lines USING(invoice_no) JOIN price_cards USING(card)",
    ),
}

# Physical table names and join keys are explicit in each alternative training answer.
FIELDS = {
    "flat": (
        "till_rows x",
        "x.sale_no",
        "x.purchased",
        "x.sku",
        "x.quantity*x.unit_cents",
        "till_rows y",
        "y.sale_no",
        "y.sku",
    ),
    "register": (
        "slips h JOIN entries x ON x.slip=h.id",
        "h.id",
        "h.sold_on",
        "x.item",
        "x.line_cents",
        "entries y",
        "y.slip",
        "y.item",
    ),
    "catalog": (
        "purchases h JOIN scans x ON x.purchase=h.id JOIN stock s ON s.code=x.stock_code",
        "h.id",
        "h.booked",
        "s.name",
        "x.amount_cents",
        "scans y JOIN stock d ON d.code=y.stock_code",
        "y.purchase",
        "d.name",
    ),
}


def varied_sql(task, style, whole):
    table, key, day, product, amount, lookup, other_key, other_product = FIELDS[task["schema_family"]]
    contract = task["contract"]
    item = "'" + contract["product"].replace("'", "''") + "'"
    dates = f"{day} >= '{contract['start_inclusive']}' AND {day} < '{contract['end_exclusive']}'"
    matched = f"{product} = {item}"
    if style == 0:
        predicate = f"{key} IN (SELECT {other_key} FROM {lookup} WHERE {other_product} = {item})" if whole else matched
        return f"SELECT COALESCE(SUM({amount}), 0) FROM {table} WHERE {dates} AND {predicate}"
    if style == 1:
        conditional = (
            f"EXISTS (SELECT 1 FROM {lookup} WHERE {other_key}={key} AND {other_product}={item})" if whole else matched
        )
        return f"SELECT IFNULL(SUM(CASE WHEN {conditional} THEN {amount} ELSE 0 END), 0) FROM {table} WHERE {dates}"
    part = f"SUM({amount})" if whole else f"SUM(CASE WHEN {matched} THEN {amount} ELSE 0 END)"
    grouping = f"SELECT {part} AS revenue FROM {table} WHERE {dates} GROUP BY {key}"
    if whole:
        grouping += f" HAVING MAX(CASE WHEN {matched} THEN 1 ELSE 0 END)=1"
    if style == 2:
        return f"SELECT COALESCE(SUM(revenue),0) FROM ({grouping}) AS receipts"
    return f"WITH receipt_sums AS ({grouping}) SELECT IFNULL(SUM(revenue),0) FROM receipt_sums"


def hashes(root):
    result = {split: fingerprint(root, split) for split in SPLITS}
    for style in ("uniform", "varied"):
        result[style] = {
            arm: hashlib.sha256((root / style / (arm + ".jsonl")).read_bytes()).hexdigest()
            for arm in ("paired", "vanilla")
        }
    return result


def generate(destination):
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as stage:
        root = Path(stage) / "corpus"
        for split, (count, _, _, _) in SPLITS.items():
            rng = random.Random("glimmer-spending-v2/73/" + split)
            tasks = []
            varied = []
            for idx in range(count):
                pair = store_case(
                    root, split, idx, rng, splits=SPLITS, wording_sets=WORDING, layout_specs=SCHEMAS, tag="v2-"
                )
                if split == "test" and pair[0]["schema_family"] == "channels":
                    for task in pair:
                        task["schema"] += (
                            " The web and shop tables cover distinct purchases. The report covers both channels."
                        )
                tasks.extend(pair)
                if split == "train":
                    for side, task in enumerate(pair):
                        style = (idx // 3 + side) % 4
                        sql = varied_sql(task, style, bool(side))
                        for fixture in task["fixtures"]:
                            db = root / fixture
                            if reference(db, sql) != reference(db, task["sql"]):
                                raise ValueError(f"Alternative SQL failed in {fixture}")
                        varied.append({**task, "sql": sql})
            dump_rows(root / (split + ".jsonl"), tasks)
            if split == "train":
                for name, examples in (("uniform", tasks), ("varied", varied)):
                    (root / name).mkdir()
                    export_training(root / name, examples, random.Random(73))
        (root / "seed.txt").write_text("73\n")
        manifest = hashes(root)
        seal = HERE / "fingerprints.json"
        if seal.exists() and json.loads(seal.read_text()) != manifest:
            raise ValueError("Generated records differ from the frozen v2 corpus")
        (root / "fingerprints.json").write_text(json.dumps(manifest, indent=2) + "\n")
        root.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus", type=Path)
    args = parser.parse_args()
    generate(args.corpus)
    sys.stdout.write("Generated 72 practice pairs, 8 development pairs and 24 fresh quiz pairs.\n")
