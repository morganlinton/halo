"""Independent validation with new wording, database designs and synthetic receipts."""

import argparse
import json
import random
import sys
from pathlib import Path

from ..generate import dump_rows
from ..paraphrases.prepare import sha, wording
from ..questions import messages
from ..spending import fingerprint, store_case
from ..wording_control.quiz import summarize


# Calendar and product dictionaries use surrogate keys. A second family stores
# the date and product on each line, with a separate table of transaction membership.
def layout(calendar, unit):
    price = "single_price" if unit else "billed_total"
    value = "price" if unit else "units*price"
    cents = f"x.{price}*x.packs" if unit else f"x.{price}"
    if calendar:
        ddl = f"""CREATE TABLE trading_days(d INTEGER PRIMARY KEY, iso TEXT UNIQUE);
CREATE TABLE assortment(s INTEGER PRIMARY KEY, title TEXT UNIQUE);
CREATE TABLE sales_log(ref INTEGER,d INTEGER REFERENCES trading_days,s INTEGER REFERENCES assortment,packs INTEGER,{price} INTEGER);"""
        load = f"""INSERT INTO trading_days(iso) SELECT DISTINCT day FROM src;
INSERT INTO assortment(title) SELECT DISTINCT product FROM src;
INSERT INTO sales_log SELECT ticket,d,s,units,{value} FROM src JOIN trading_days ON day=iso JOIN assortment ON product=title;"""
        sql = f"SELECT x.ref ticket,iso day,title product,{cents} cents FROM sales_log x JOIN trading_days USING(d) JOIN assortment USING(s)"
    else:
        ddl = f"""CREATE TABLE postings(post_id INTEGER PRIMARY KEY, posted TEXT, stock_name TEXT,packs INTEGER,{price} INTEGER);
CREATE TABLE allocations(post_id INTEGER PRIMARY KEY REFERENCES postings,checkout_ref INTEGER);"""
        load = f"INSERT INTO postings SELECT rowid,day,product,units,{value} FROM src; INSERT INTO allocations SELECT rowid,ticket FROM src;"
        sql = f"SELECT checkout_ref ticket,posted day,stock_name product,{cents} cents FROM postings x JOIN allocations USING(post_id)"
    return ddl, load, sql


FORMS = (
    (
        "The {item} department gets credit only for its own merchandise. What should it book for {month}?",
        "The {item} department gets credit for the full checkout whenever a customer buys that product. What should it book for {month}?",
    ),
    (
        "Audit {month}. What is the sum of the charges specifically attributable to {item}?",
        "Audit {month}. What is the sum of the final bills that have at least one charge for {item}?",
    ),
    (
        "I need a {month} sales figure for {item}. Exclude the rest of each shopper’s bill.",
        "I need a {month} sales figure for trips involving {item}. Include the rest of each shopper’s bill.",
    ),
    (
        "Pull the {month} transactions involving {item}. Across them, how much went toward that product?",
        "Pull the {month} transactions involving {item}. Across them, how much did shoppers spend in total?",
    ),
)


def generate(root):
    root.mkdir(parents=True)
    rng = random.Random("independent-transfer/1")
    rows = []
    for i in range(24):
        name = ("calendar" if i % 2 else "allocation") + ("_unit" if (i // 2) % 2 else "_total")
        pair = store_case(
            root,
            "validation",
            i,
            rng,
            splits={
                "validation": (24, 2045, (name,), ("carafes", "trivets", "ladles", "saucers", "graters", "sieves"))
            },
            wording_sets={"validation": [("{scope}", ("item", "whole"))]},
            layout_specs={name: layout(i % 2, (i // 2) % 2)},
        )
        for j, form in enumerate(FORMS):
            for side, t in enumerate(pair):
                metric = ("item", "whole")[side]
                key = f"{t['group']}-{j}"
                rows.append(
                    {
                        **t,
                        "id": key + "-" + metric,
                        "pair": key,
                        "style": str(j),
                        "template_family": f"transfer-{j}",
                        "schema": t["schema"]
                        + " Monetary columns are in cents. Packs gives the number of units on a line.",
                        "question": wording(t, form, side),
                        "contract": {**t["contract"], "metric": metric},
                    }
                )
    dump_rows(root / "validation.jsonl", rows)
    dump_rows(root / "test.jsonl", rows)
    rng.shuffle(rows)
    dump_rows(root / "prompts.jsonl", [{"id": t["id"], "messages": messages(t)} for t in rows])
    return seal(root)


def seal(root):
    if (root / "test.jsonl").read_bytes() != (root / "validation.jsonl").read_bytes():
        raise ValueError("Mismatched task exports")
    return {"quiz": fingerprint(root, "validation"), "prompts": sha(root / "prompts.jsonl")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    actual = seal(args.root) if args.predictions else generate(args.root)
    if actual != json.loads(Path(__file__).with_name("validation.json").read_text()):
        raise ValueError("Validation inputs changed")
    if args.predictions:
        sys.stdout.write(json.dumps(summarize(args.root, args.predictions), indent=2) + "\n")
