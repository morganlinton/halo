"""Cross receipt layout exposure with ordinary versus paired Halo supervision."""

import argparse
import json
import random
from collections import Counter
from pathlib import Path

from ..evaluate import reference
from ..generate import dump_rows, export_training
from ..muse.prepare import render_training
from ..paraphrases.design import TRAIN
from ..paraphrases.prepare import HERE as PRIOR
from ..paraphrases.prepare import probe, sha, wording
from ..spending import store_case

HERE = Path(__file__).resolve().parent
NAMES = (
    "bills charges rates bill_id sold_on article pieces each_cents subtotal_cents",
    "visits scans offers visit_no visit_day label count_sold price_cents extended_cents",
    "invoices details goods invoice_key invoice_date description quantity cost_cents line_cents",
)
PRODUCTS = ("scarves", "baskets", "candles", "notebooks", "towels", "lamps", "pillows", "mugs")


def layout(vocab, shape):
    h, detail_table, p, k, d, n, q, u, a = NAMES[vocab].split()
    header = f"CREATE TABLE {h}({k} INTEGER PRIMARY KEY,{d} TEXT); "
    load = f"INSERT INTO {h} SELECT DISTINCT ticket,day FROM src; "
    join = f"{h} h JOIN {detail_table} l ON l.{k}=h.{k}"
    day, product = f"h.{d}", f"l.{n}"
    if shape == 0:
        ddl = f"CREATE TABLE {detail_table}({k} INTEGER,{d} TEXT,{n} TEXT,{a} INTEGER);"
        load = f"INSERT INTO {detail_table} SELECT ticket,day,product,units*price FROM src;"
        join, day, amount = f"{detail_table} l", f"l.{d}", f"l.{a}"
    elif shape == 1:
        ddl = header + f"CREATE TABLE {detail_table}({k} INTEGER,{n} TEXT,{q} INTEGER,{u} INTEGER);"
        load += f"INSERT INTO {detail_table} SELECT ticket,product,units,price FROM src;"
        amount = f"l.{q}*l.{u}"
    elif shape in (2, 3):
        # A product can sell at different prices. Keep the product and its catalog attribute together.
        detail, catalog = (q, u) if shape == 2 else (u, q)
        ddl = (
            header
            + f"CREATE TABLE {detail_table}({k} INTEGER,offer_id INTEGER,{detail} INTEGER); CREATE TABLE {p}(offer_id INTEGER PRIMARY KEY,{n} TEXT,{catalog} INTEGER);"
        )
        key, value = ("price", "units") if shape == 2 else ("units", "price")
        load += f"INSERT INTO {p}({n},{catalog}) SELECT DISTINCT product,{key} FROM src; INSERT INTO {detail_table} SELECT ticket,offer_id,{value} FROM src JOIN {p} ON {n}=product AND {catalog}={key};"
        join += f" JOIN {p} p ON p.offer_id=l.offer_id"
        product, amount = f"p.{n}", f"l.{detail}*p.{catalog}"
    else:
        raise ValueError(shape)
    projection = f"SELECT l.{k} AS ticket,{day} AS day,{product} AS product,{amount} AS cents FROM {join}"
    return ddl, load, projection


def target(projection, contract, whole, exists):
    start, stop, item = (contract[k] for k in ("start_inclusive", "end_exclusive", "product"))
    sql = f"WITH lines AS ({projection}) SELECT COALESCE(SUM(cents),0) FROM lines WHERE day >= '{start}' AND day < '{stop}' AND "
    if not whole:
        return sql + f"product='{item}'"
    if exists:
        return sql + f"EXISTS (SELECT 1 FROM lines x WHERE x.ticket=lines.ticket AND x.product='{item}')"
    return sql + f"ticket IN (SELECT ticket FROM lines WHERE product='{item}')"


def cases(root, i):
    variants = []
    totals = None
    for shape in range(4):
        vocab = i // 16
        name = f"layout_{vocab}_{shape}"
        spec = layout(vocab, shape)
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
        values = []
        for side, t in enumerate(pair):
            t["question"] = wording(t, TRAIN[(i // 4 + i % 4) % 4], side)
            t["template_family"] = f"practice-{(i // 4 + i % 4) % 4}"
            sql = target(spec[2], t["contract"], side, (i // 4) % 2)
            for db in t["fixtures"]:
                gold = reference(root / db, t["sql"])
                if gold != reference(root / db, sql):
                    raise ValueError("Incorrect SQL target")
                values.append(gold["rows"])
            t["sql"] = sql
        if totals is not None and values != totals:
            raise ValueError("Layout changed the answers")
        totals = values
        variants.append(pair)
    return variants


def build(root, snapshot):
    root.mkdir(parents=True)
    rows = {"fixed": [], "rotate": []}
    for i in range(48):
        variants = cases(root, i)
        for view in range(4):
            for name, index in (("fixed", i % 4), ("rotate", (i + view) % 4)):
                for side, t in enumerate(variants[index]):
                    pair = f"case-{i}-{view}"
                    rows[name].append({**t, "group": f"case-{i}", "pair": pair, "id": f"{pair}-{side}"})
    for key in ("question", "schema", "template_family"):
        if Counter(t[key] for t in rows["fixed"]) != Counter(t[key] for t in rows["rotate"]):
            raise ValueError(key)
    return render_study(root, snapshot, rows)


def render_study(root, snapshot, rows):
    hashes, stats = {}, {}
    for name, tasks in rows.items():
        data = root / name
        data.mkdir()
        dump_rows(data / "tasks.jsonl", tasks)
        export_training(data, tasks, random.Random(362))
        expected = {arm: sha(data / (arm + ".jsonl")) for arm in ("paired", "vanilla")}
        dest = root / "inputs" / name
        stats[name] = render_training(data, dest, snapshot, expected)
        for arm in expected:
            hashes[f"{name}/{arm}.jsonl"] = sha(dest / (arm + ".jsonl"))
    tokens = [s["tokens"] for cond in stats.values() for s in cond.values()]
    if max(tokens) / min(tokens) > 1.025:
        raise ValueError("Unmatched budgets")
    dev = probe(root / "dev", "dev")
    if dev != json.loads((PRIOR / "seal.json").read_text())["dev"]:
        raise ValueError("Development quiz changed")
    seal = {"training": hashes, "dev": dev}
    (root / "seal.json").write_text(json.dumps(seal, indent=2) + "\n")
    (root / "tokens.json").write_text(json.dumps(stats, indent=2) + "\n")
    return seal


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--snapshot")
    args = parser.parse_args()
    if build(args.root, args.snapshot) != json.loads((HERE / "seal.json").read_text()):
        raise ValueError("Inputs differ from the registered experiment")
