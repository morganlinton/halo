"""Generate and verify the frozen or seeded spending quiz on CPU."""

import random

from ..generate import dump_rows
from ..spending import store_case

LAYOUTS = {
    "charge_postings": (
        "CREATE TABLE tags(tag_no INTEGER PRIMARY KEY, receipt_no INTEGER, bought_on TEXT, item_name TEXT); "
        "CREATE TABLE postings(tag_no INTEGER REFERENCES tags, extended_cents INTEGER);",
        "INSERT INTO tags SELECT rowid,ticket,day,product FROM src; "
        "INSERT INTO postings SELECT rowid,units*price FROM src;",
        "SELECT receipt_no AS ticket,bought_on AS day,item_name AS product,extended_cents AS cents "
        "FROM tags JOIN postings USING(tag_no)",
    ),
    "daily_batches": (
        "CREATE TABLE batches(batch INTEGER PRIMARY KEY, business_date TEXT); "
        "CREATE TABLE sales(sale INTEGER PRIMARY KEY, batch INTEGER REFERENCES batches); "
        "CREATE TABLE goods(sale INTEGER REFERENCES sales, description TEXT, sold_units INTEGER, unit_cents INTEGER);",
        "INSERT INTO batches(business_date) SELECT DISTINCT day FROM src ORDER BY day; "
        "INSERT INTO sales SELECT DISTINCT ticket,batch FROM src JOIN batches ON business_date=day; "
        "INSERT INTO goods SELECT ticket,product,units,price FROM src;",
        "SELECT sale AS ticket,business_date AS day,description AS product,sold_units*unit_cents AS cents "
        "FROM goods JOIN sales USING(sale) JOIN batches USING(batch)",
    ),
}
SPLIT = {"test": (24, 2100, tuple(LAYOUTS), ("whistles", "tongs", "clips", "dowels", "rivets", "funnels"))}
STEMS = {
    "test": (
        (
            "Take the slips from {month} that mention {item}. What amount would I get by adding {scope}?",
            ("the prices charged for that merchandise", "the bottom-line figures on those slips"),
        ),
        (
            "I need one figure for {month}. For each checkout involving {item}, credit {scope}. How much is that altogether?",
            ("the part paid for that product", "the amount the shopper paid at the till"),
        ),
        (
            "For {month}, picture highlighting {scope}. How much money would be highlighted?",
            ("each charge for {item}", "every charge on each bill showing {item}"),
        ),
        (
            "Start with all the takings in {month}. Cross out {scope}. What amount remains?",
            ("every charge for goods other than {item}", "every sale where nobody bought {item}"),
        ),
    )
}


def generate_quiz(quiz, *, fresh_seed=None):
    splits = SPLIT
    tag = "wording-"
    # Integer equivalent of the original Python v2 seed, preserving the archived stream.
    rng = random.Random(2849438129848480352242417187317890282810124747473996277655784058555484687547041290454146648274670902825129579896970601188051816663704058387263802779162681306433525623169606775460276484168964387380352578674856022758189467084624998431872765663)
    if fresh_seed is not None:
        # Preserve the original variable-seed stream across the module rename.
        prefix = (175793089369688682725824310112345296143802929283326563473521199).to_bytes(26, "big")
        rng = random.Random(prefix + str(fresh_seed).encode())
        year = 2200 + 2 * rng.randrange(80)
        products = ("gaskets", "rasps", "sprockets", "calipers", "mallets", "shims")
        splits = {"test": (24, year, tuple(LAYOUTS), products)}
        tag = f"fresh-{fresh_seed}-"
    tasks = []
    for idx in range(splits["test"][0]):
        tasks.extend(
            store_case(quiz, "test", idx, rng, splits=splits, wording_sets=STEMS, layout_specs=LAYOUTS, tag=tag)
        )
    dump_rows(quiz / "test.jsonl", tasks)
    return tasks
