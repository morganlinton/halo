"""Cross the four previously scored wordings with exactly the same receipts."""

import argparse
import hashlib
import json
import random
import sqlite3
import sys
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date
from pathlib import Path

from ..evaluate import reference, score
from ..generate import dump_rows
from ..questions import messages
from ..spending import FIXTURES, NOTES, fingerprint, records
from ..wording_pilot.quiz_data import LAYOUTS, STEMS

PRODUCTS = ("rasps", "shims", "calipers", "gaskets", "sprockets", "mallets", "spindles", "brackets")
STYLES = ("slips", "credit", "highlight", "cross_out")
SEAL = Path(__file__).with_name("seal.json")


def generate(root):
    root.mkdir(parents=True, exist_ok=False)
    folder = root / "test"
    folder.mkdir()
    fixtures = [f"test/{name}.sqlite" for name in FIXTURES]
    ddl, load, projection = LAYOUTS["charge_postings"]
    # Integer equivalent of the original Python v2 seed, preserving the archived stream.
    rng = random.Random(39543897737532867523480256501359603477228935710001217931980490271095700879920856134950577251223613282636124879900033560860279414185230959946385346161682608040792829129158195021744530044322362153514157560232793193160835154195)
    tasks, source = [], defaultdict(list)
    for i, item in enumerate(PRODUCTS):
        # Months are separated so each case's out-of-month sales stay outside all other cases.
        start = date(2160 + i // 4, 1 + 3 * (i % 4), 1)
        stop = start.replace(month=start.month + 1)
        month = start.strftime("%B %Y")
        for path, rows in zip(
            fixtures, records(rng, start, stop, item, PRODUCTS[(i + 1) % len(PRODUCTS)]), strict=True
        ):
            source[path].extend((ticket + 10000 * i, day, sku, qty, price) for ticket, day, sku, qty, price in rows)
        period = f"WITH period AS ({projection}) SELECT COALESCE(SUM(cents),0) FROM period WHERE day >= '{start}' AND day < '{stop}' AND "
        queries = (
            period + f"product='{item}'",
            period + f"ticket IN (SELECT ticket FROM period WHERE product='{item}')",
        )
        for style, (stem, scopes) in zip(STYLES, STEMS["test"], strict=True):
            pair = f"fixed-{i:02d}-{style}"
            for metric, scope, sql in zip(("item", "whole"), scopes, queries, strict=True):
                tasks.append(
                    {
                        "id": f"{pair}-{metric}",
                        "pair": pair,
                        "group": f"fixed-{i:02d}",
                        "style": style,
                        "topic": "spending",
                        "slot": None,
                        "ordered": False,
                        "schema": ddl + NOTES,
                        "fixtures": fixtures,
                        "question": stem.format(month=month, item=item, scope=scope.format(item=item)),
                        "sql": sql,
                        "contract": {
                            "metric": metric,
                            "product": item,
                            "start_inclusive": str(start),
                            "end_exclusive": str(stop),
                            "denominator": "none (sum)",
                            "unit": "integer cents",
                            "empty": 0,
                            "ties": "count every charge once, including equal amounts",
                        },
                    }
                )
    for name, path in zip(FIXTURES, fixtures, strict=True):
        with closing(sqlite3.connect(root / path)) as db:
            db.executescript(ddl + " CREATE TEMP TABLE src(ticket,day,product,units,price);")
            db.executemany("INSERT INTO src VALUES (?,?,?,?,?)", source[path])
            db.executescript(load)
        for task in tasks:
            c = task["contract"]
            period_rows = [r for r in source[path] if c["start_inclusive"] <= r[1] < c["end_exclusive"]]
            tickets = {r[0] for r in period_rows if r[2] == c["product"]}
            item = sum(r[3] * r[4] for r in period_rows if r[2] == c["product"])
            whole = sum(r[3] * r[4] for r in period_rows if r[0] in tickets)
            expected = item if c["metric"] == "item" else whole
            if reference(root / path, task["sql"])["rows"] != [[expected]] or (item == whole) != (
                name in ("coincident", "no_target")
            ):
                raise ValueError(f"Reference mismatch: {task['id']} on {name}")
    dump_rows(root / "test.jsonl", tasks)
    # Each prompt is a separate conversation. All models see the same shuffled order.
    rng.shuffle(tasks)
    dump_rows(root / "prompts.jsonl", [{"id": t["id"], "messages": messages(t)} for t in tasks])


def seal(root):
    return {
        "quiz": fingerprint(root, "test"),
        "prompts": hashlib.sha256((root / "prompts.jsonl").read_bytes()).hexdigest(),
    }


def summarize(root, output):
    tasks = [json.loads(line) for line in (root / "test.jsonl").read_text().splitlines()]
    rows = [json.loads(line) for line in output.read_text().splitlines()]
    prompts = [json.loads(line)["id"] for line in (root / "prompts.jsonl").read_text().splitlines()]
    if [row["id"] for row in rows] != prompts:
        raise ValueError("Missing, repeated or reordered predictions")
    report = score(root, tasks, {row["id"]: row["output"] for row in rows})
    styles, cases, counts = defaultdict(Counter), defaultdict(dict), Counter()
    for task, row in zip(tasks, report["details"], strict=True):
        metric = task["contract"]["metric"]
        passed = row["status"] == "correct"
        styles[task["style"]][metric] += int(passed)
        cases[task["group"]].setdefault(metric, []).append(passed)
    for case in cases.values():
        for metric, outcomes in case.items():
            counts[f"{metric}_all_four"] += int(all(outcomes))
            counts[f"{metric}_mixed"] += int(any(outcomes) and not all(outcomes))
        counts["both_all_four"] += int(all(all(outcomes) for outcomes in case.values()))
    return {"cases": len(cases), "by_style": styles, "robustness": counts, **report}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    if not args.predictions:
        generate(args.root)
    if seal(args.root) != json.loads(SEAL.read_text()):
        raise ValueError("Fixed wording probe differs from its seal")
    if args.predictions:
        sys.stdout.write(json.dumps(summarize(args.root, args.predictions), indent=2) + "\n")
