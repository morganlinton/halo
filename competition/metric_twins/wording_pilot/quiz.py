"""Build the independently worded quiz and its four matched Glimmer training arms."""

import argparse
import hashlib
import json
import random
import sys
import tempfile
from pathlib import Path

from ..generate import dump_rows
from ..muse.prepare import render_training
from ..questions import messages
from ..spending import fingerprint, store_case
from .pilot import CONDITIONS, build

HERE = Path(__file__).resolve().parent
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


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate_quiz(quiz):
    rng = random.Random("metric-twins/wording-quiz/2026-12-02")
    tasks = []
    for idx in range(SPLIT["test"][0]):
        tasks.extend(
            store_case(
                quiz, "test", idx, rng, splits=SPLIT, wording_sets=STEMS, layout_specs=LAYOUTS, tag="wording-"
            )
        )
    dump_rows(quiz / "test.jsonl", tasks)
    return tasks


def assemble(practice, out, snapshot):
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp) / "experiment"
        root.mkdir()
        checks = build(practice, HERE / "reviewed.json", root / "training")
        quiz = root / "quiz"
        tasks = generate_quiz(quiz)
        inputs = root / "inputs"
        inputs.mkdir()
        dump_rows(inputs / "quiz.jsonl", [{"id": t["id"], "messages": messages(t)} for t in tasks])
        stats, training = {}, {}
        for condition in CONDITIONS:
            source = root / "training" / condition
            folder = inputs / condition
            expected = {arm: sha(source / (arm + ".jsonl")) for arm in ("vanilla", "paired")}
            stats[condition] = render_training(source, folder, snapshot, expected)
            for arm in ("vanilla", "paired"):
                name = f"{condition}/{arm}.jsonl"
                training[name] = sha(inputs / name)
        quiz_hash = sha(inputs / "quiz.jsonl")
        seal = {"test": fingerprint(quiz, "test"), "prompts": quiz_hash, "training": training}
        if json.loads((HERE / "seal.json").read_text()) != seal:
            raise ValueError("Rebuilt data differs from the frozen wording experiment")
        (inputs / "training.sha256").write_text("".join(f"{v}  {k}\n" for k, v in training.items()))
        (inputs / "quiz.sha256").write_text(f"{quiz_hash}  quiz.jsonl\n")
        (root / "tokens.json").write_text(json.dumps(stats, indent=2) + "\n")
        root.rename(out)
    return checks, stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("practice", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--snapshot")
    args = parser.parse_args()
    checks, stats = assemble(args.practice, args.out, args.snapshot)
    sys.stdout.write(f"72 practice pairs, {checks} practice checks, 24 quiz pairs, 192 quiz checks.\n")
    sys.stdout.write(json.dumps(stats, indent=2) + "\n")
