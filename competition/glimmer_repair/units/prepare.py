"""Cross question scope with how a store represents a line charge."""

import argparse
import json
import random
from pathlib import Path

from ..columns.prepare import VOCAB
from ..evaluate import reference
from ..paraphrases.design import TRAIN
from ..paraphrases.prepare import wording
from ..schema_practice.prepare import PRODUCTS, render_study, target
from ..spending import store_case

HERE = Path(__file__).resolve().parent
PRICES = (
    ("price_per_piece", "line_amount"),
    ("each_cents", "extended_cents"),
    ("unit_price", "line_total"),
    ("cents_per_item", "subtotal_cents"),
)


def layout(i, unit):
    header, lines, key, day, item, qty, _, _ = VOCAB[i % 4].split()
    amount = PRICES[(i // 4 + i % 4) % 4][int(not unit)]
    value = "price" if unit else "units*price"
    shape = (i // 16 + i // 4 + i) % 4
    ddl = f"CREATE TABLE {header}({key} INTEGER PRIMARY KEY,{day} TEXT); "
    load = f"INSERT INTO {header} SELECT DISTINCT ticket,day FROM src; "
    source = f"{header} h JOIN {lines} l ON l.{key}=h.{key}"
    product = f"l.{item}"
    count = f"l.{qty}"
    money = f"l.{amount}"
    if shape == 0:
        ddl += f"CREATE TABLE {lines}({key} INTEGER,{item} TEXT,{qty} INTEGER,{amount} INTEGER);"
        load += f"INSERT INTO {lines} SELECT ticket,product,units,{value} FROM src;"
    else:
        # Move a different field to a line extension. Both representations
        # have a quantity, including stores whose line charge already includes it.
        fields = [(item, "TEXT", "product"), (qty, "INTEGER", "units"), (amount, "INTEGER", value)]
        moved = fields.pop(shape - 1)
        ddl += (
            f"CREATE TABLE {lines}(entry_no INTEGER PRIMARY KEY,{key} INTEGER,"
            + ",".join(f"{n} {kind}" for n, kind, _ in fields)
            + "); "
        )
        ddl += f"CREATE TABLE attributes(entry_no INTEGER PRIMARY KEY,{moved[0]} {moved[1]});"
        load += f"INSERT INTO {lines} SELECT rowid,ticket," + ",".join(expr for _, _, expr in fields) + " FROM src;"
        load += f"INSERT INTO attributes SELECT rowid,{moved[2]} FROM src;"
        source += " JOIN attributes a ON a.entry_no=l.entry_no"
        if shape == 1:
            product = f"a.{item}"
        elif shape == 2:
            count = f"a.{qty}"
        else:
            money = f"a.{amount}"
    correct, wrong = (f"{money}*{count}", money) if unit else (money, f"{money}*{count}")

    def projection(expr):
        return f"SELECT h.{key} AS ticket,h.{day} AS day,{product} AS product,{expr} AS cents FROM {source}"

    return (ddl, load, projection(correct)), projection(wrong)


def cases(root, i):
    totals = None
    for unit in (False, True):
        spec, wrong = layout(i, unit)
        label = "unit" if unit else "extended"
        family = f"practice_{i % 64}_{label}"
        pair = store_case(
            root,
            "train",
            i,
            random.Random(f"units/1/{i}"),
            splits={"train": (96, 1990, (family,), PRODUCTS)},
            wording_sets={"train": [("{scope}", ("item", "whole"))]},
            layout_specs={family: spec},
            tag=label + "-",
        )
        values = []
        form = (i // 16 + i // 4) % 4
        for side, t in enumerate(pair):
            sql = target(spec[2], t["contract"], side, i % 2)
            trap = target(wrong, t["contract"], side, i % 2)
            matches = []
            for db in t["fixtures"]:
                gold = reference(root / db, t["sql"])
                if reference(root / db, sql) != gold:
                    raise ValueError("Incorrect training answer")
                values.append(gold["rows"])
                matches.append(reference(root / db, trap) == gold)
            if all(matches) or not any(matches):
                raise ValueError("Uninformative quantity trap")
            yield {
                **t,
                "group": f"sale-{i}",
                "template_family": f"practice-{form}",
                "question": wording(t, TRAIN[form], side),
                "sql": sql,
                "wrong_quantity_sql": trap,
                "contract": {**t["contract"], "price_basis": label},
            }
        if totals is not None and totals != values:
            raise ValueError("Representations disagree")
        totals = values


def build(root, snapshot):
    root.mkdir(parents=True)
    scope = [t for i in range(96) for t in cases(root, i)]
    units = [{**t, "pair": t["group"] + "-" + t["contract"]["metric"]} for t in scope]
    return render_study(root, snapshot, {"scope": scope, "units": units})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--snapshot")
    args = parser.parse_args()
    if build(args.root, args.snapshot) != json.loads((HERE / "seal.json").read_text()):
        raise ValueError("Inputs differ from registered study")
