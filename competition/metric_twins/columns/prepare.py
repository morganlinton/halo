"""Teach column selection by moving fields and contrasting paid and advertised amounts."""

import argparse
import json
import random
from collections import Counter
from datetime import date
from pathlib import Path

from ..evaluate import reference
from ..paraphrases.prepare import wording
from ..schema_practice.prepare import PRODUCTS, render_study, target
from ..spending import records, store_case

HERE = Path(__file__).resolve().parent
VOCAB = (
    "sales detail sale_no bought_on goods units_sold paid advertised",
    "checks entries check_id sold_at label pieces charged list",
    "purchases amounts basket purchase_day article qty actual retail",
    "transactions breakdown txn_id checkout_date merchandise count_bought net sticker",
)
FORMS = (
    (
        "For {month}, total the {item} sold, using VALUE.",
        "For {month}, total every line on purchases containing {item}, using VALUE.",
    ),
    (
        "Using VALUE, total just the {item} on purchases made in {month}.",
        "Using VALUE, total every line on purchases made in {month} that included {item}.",
    ),
    (
        "In {month}, how much were the {item} alone worth at VALUE?",
        "In {month}, how much were complete checkouts containing {item} worth at VALUE?",
    ),
    (
        "Add up {item} bought in {month}. Use VALUE.",
        "Add up all goods on the same receipts as {item} bought in {month}, including the {item}. Use VALUE.",
    ),
)


def layout(vocab, shape):
    left, right, key, day, product, qty, paid, advertised = VOCAB[vocab].split()
    direct = shape in (0, 1)
    suffix = "_line_cents" if direct else "_each_cents"
    paid += suffix
    advertised += suffix
    # The two prices coincide on single-line sales. Mixed baskets contain discounts.
    discount = "CASE WHEN ticket IN (SELECT ticket FROM src GROUP BY ticket HAVING COUNT(*)>1) THEN 17 ELSE 0 END"
    alternate = f"(price + ({discount}))"
    factor = "units*" if direct else ""
    fields = [
        (key, "INTEGER", "ticket"),
        (day, "TEXT", "day"),
        (product, "TEXT", "product"),
        (qty, "INTEGER", "units"),
        (paid, "INTEGER", factor + "price"),
        (advertised, "INTEGER", factor + alternate),
    ]
    # Placement is independent of the requested price. A row key joins individual
    # lines while the purchase key groups every line on the same receipt.
    groups = ({}, {})
    for name, kind, expr in fields:
        move = (
            False,
            name in (product, paid, advertised),
            name in (product, paid, advertised),
            name in (key, day, qty, advertised),
        )[shape]
        groups[int(move)][name] = (kind, expr)
    ddl = load = ""
    col = {}
    for alias, table, group in zip(("a", "b"), (left, right), groups, strict=True):
        if not group:
            continue
        names = sorted(group)
        ddl += (
            f"CREATE TABLE {table}(line_id INTEGER PRIMARY KEY,"
            + ",".join(f"{n} {group[n][0]}" for n in names)
            + "); "
        )
        load += f"INSERT INTO {table} SELECT rowid," + ",".join(group[n][1] for n in names) + " FROM src;"
        col.update({n: f"{alias}.{n}" for n in names})
    source = f"{left} a"
    if groups[1]:
        source += f" JOIN {right} b ON b.line_id=a.line_id"
    amount = col[paid] if direct else f"{col[qty]}*{col[paid]}"
    projection = (
        f"SELECT {col[key]} AS ticket,{col[day]} AS day,{col[product]} AS product,{amount} AS cents FROM {source}"
    )
    return (ddl, load, projection), col[paid], col[advertised]


def oracle(i, contract):
    rng = random.Random(f"layout/1/{i}")
    item, other = rng.sample(PRODUCTS, 2)
    start, stop = map(date.fromisoformat, (contract["start_inclusive"], contract["end_exclusive"]))
    if item != contract["product"]:
        raise ValueError("Mismatched source records")
    for rows in records(rng, start, stop, item, other):
        counts = Counter(r[0] for r in rows)
        period = [r for r in rows if str(start) <= r[1] < str(stop)]
        tickets = {r[0] for r in period if r[2] == item}
        yield [
            [
                sum(
                    q * (price + 17 * listed * (counts[t] > 1))
                    for t, _, n, q, price in period
                    if (t in tickets if whole else n == item)
                )
                for whole in (False, True)
            ]
            for listed in (False, True)
        ]


def examples(root, i):
    form = (i // 4 + i % 4) % 4
    for shape in (i % 4, (i + 2) % 4):
        spec, paid, advertised = layout(i // 12, shape)
        name = f"columns_{i // 12}_{shape}"
        pair = store_case(
            root,
            "train",
            i,
            random.Random(f"layout/1/{i}"),
            splits={"train": (48, 2016, (name,), PRODUCTS)},
            wording_sets={"train": [("{scope}", ("item", "whole"))]},
            layout_specs={name: spec},
            tag=name + "-",
        )
        expected = list(oracle(i, pair[0]["contract"]))
        for listed, basis in enumerate(("actual checkout prices", "advertised list prices")):
            questions = tuple(q.replace("VALUE", basis) for q in FORMS[form])
            for side, t in enumerate(pair):
                sql = target(spec[2], t["contract"], side, (i // 4) % 2)
                alternate = sql.replace(paid, advertised)
                if listed:
                    sql, alternate = alternate, sql
                matches = []
                for fixture, totals in zip(t["fixtures"], expected, strict=True):
                    db = root / fixture
                    gold = reference(db, sql)
                    if gold["rows"] != [[totals[listed][side]]]:
                        raise ValueError("Target disagrees with source records")
                    matches.append(reference(db, alternate) == gold)
                if matches != [True, False, False, True]:
                    raise ValueError("Wrong price must pass the simple store and fail both mixed stores")
                yield {
                    **t,
                    "question": wording(t, questions, side),
                    "template_family": f"columns-{form}",
                    "group": f"case-{i}",
                    "pair": f"{t['pair']}-{listed}",
                    "id": f"{t['id']}-{listed}",
                    "contract": {
                        **t["contract"],
                        "metric": ("target item value", "whole purchase value on qualifying purchases")[side],
                        "valuation": basis,
                    },
                    "sql": sql,
                    "wrong_price_sql": alternate,
                }


def build(root, snapshot):
    root.mkdir(parents=True)
    tasks = [t for i in range(48) for t in examples(root, i)]
    return render_study(root, snapshot, {"columns": tasks})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--snapshot")
    args = parser.parse_args()
    if build(args.root, args.snapshot) != json.loads((HERE / "seal.json").read_text()):
        raise ValueError("Inputs differ from frozen experiment")
