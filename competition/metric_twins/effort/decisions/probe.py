"""Fresh transfer probe. Each ticket gets two independent executions, even after success."""

import argparse
import json
import random
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from ...evaluate import reference, score
from ...generate import dump_rows
from ...questions import messages
from ..grade import rows
from ..key_report import verify
from ..workflows import ratio

SPREAD = ("10", "10", "01", "01")
CONCENTRATED = ("11", "11", "00", "00")
CASES = {
    "spread_high": (CONCENTRATED, SPREAD),
    "spread_low": (SPREAD, CONCENTRATED),
    "asymmetric": (("11", "01", "00"), ("10", "00", "11", "11", "01")),
    "edges": (("11", "10"), ("00", "00")),
}
DDL = {
    "long": "CREATE TABLE trials(setting TEXT, ticket TEXT, run_no INTEGER, passed INTEGER)",
    "wide": "CREATE TABLE checks(profile TEXT, item TEXT, first_ok INTEGER, second_ok INTEGER)",
}
NOTES = {
    "long": "One row per execution. run_no is 1 or 2. passed is 1 for success and 0 for failure.",
    "wide": "One row per ticket and profile. first_ok and second_ok are the two execution results, 1 for success and 0 for failure. A profile is a setting and an item is a ticket.",
}
PROMPT = """Return one read-only SQLite query. Every observed ticket runs exactly twice under its setting, even after success. Use the full log. Return one row per observed setting with two columns in order, setting and requested fraction rounded to four decimal places. Include zero results. Use NULL for an empty denominator. Row order does not matter."""
WORDING = (
    (
        "What fraction of individual executions succeeded?",
        "What fraction of tickets succeeded on at least one execution?",
        "What share of tickets passed at least once?",
        "What share of tickets passed both times?",
        "Among tickets that failed the first execution, what fraction passed the second?",
        "Among tickets that passed the first execution, what fraction failed the second?",
    ),
    (
        "Count each run as its own observation. How often did it pass?",
        "Count each ticket once. How often did either or both runs pass?",
        "How often could we produce a passing result within two runs per ticket?",
        "How often could we produce a passing result on both runs per ticket?",
        "Of the initial misses, how many recovered on the rerun, as a proportion?",
        "Of the initial successes, how many broke on the rerun, as a proportion?",
    ),
)
METRICS = (
    ("passing executions", "all executions"),
    ("tickets passing at least once", "all tickets"),
    ("tickets passing at least once", "all tickets"),
    ("tickets passing twice", "all tickets"),
    ("tickets failing then passing", "tickets initially failing"),
    ("tickets passing then failing", "tickets initially passing"),
)


def value(patterns, index):
    counts = [patterns.count(s) for s in ("00", "01", "10", "11")]
    neither, recovered, regressed, both = counts
    total = len(patterns)
    return (
        ratio(recovered + regressed + 2 * both, 2 * total),
        ratio(total - neither, total),
        ratio(total - neither, total),
        ratio(both, total),
        ratio(recovered, neither + recovered),
        ratio(regressed, regressed + both),
    )[index]


def gold(layout, index):
    source = (
        "SELECT setting AS s, MAX(CASE WHEN run_no=1 THEN passed END) AS a, "
        "MAX(CASE WHEN run_no=2 THEN passed END) AS b FROM trials GROUP BY setting,ticket"
        if layout == "long"
        else "SELECT profile AS s, first_ok AS a, second_ok AS b FROM checks"
    )
    expression = (
        "(a+b)/2.0",
        "a OR b",
        "a OR b",
        "a AND b",
        "CASE WHEN a=0 THEN b END",
        "CASE WHEN a=1 THEN 1-b END",
    )[index]
    return f"WITH t AS ({source}) SELECT s, ROUND(AVG({expression}),4) FROM t GROUP BY s"


def write(path, layout, arms, rng):
    records = []
    for setting, patterns in zip(("low", "high"), arms, strict=True):
        for i, bits in enumerate(patterns):
            if layout == "long":
                records.extend((setting, str(i), n, int(bit)) for n, bit in enumerate(bits, 1))
            else:
                records.append((setting, str(i), int(bits[0]), int(bits[1])))
    rng.shuffle(records)
    with closing(sqlite3.connect(path)) as db:
        db.execute(DDL[layout])
        table = "trials" if layout == "long" else "checks"
        db.executemany(f"INSERT INTO {table} VALUES (?,?,?,?)", records)
        db.commit()


def build(root):
    root.mkdir(parents=True)
    rng = random.Random(20261203)
    tasks = []
    for layout in DDL:
        files = []
        for case, arms in CASES.items():
            path = root / f"{layout}-{case}.sqlite"
            write(path, layout, arms, rng)
            files.append(path.name)
            for i in range(len(METRICS)):
                expected = [[s, value(p, i)] for s, p in zip(("low", "high"), arms, strict=True)]
                if sorted(reference(path, gold(layout, i))["rows"]) != sorted(expected):
                    raise ValueError("Independent arithmetic disagrees with SQL")
        for form, wording in enumerate(WORDING):
            for i, question in enumerate(wording):
                topic = ("unit", "repeatability", "conditional")[i // 2]
                pair = f"{layout}-{form}-{topic}"
                tasks.append(
                    {
                        "id": f"{pair}-{i % 2}",
                        "pair": pair,
                        "topic": topic,
                        "slot": None,
                        "ordered": False,
                        "schema": DDL[layout] + ". " + NOTES[layout],
                        "instruction": PROMPT,
                        "question": question,
                        "fixtures": files,
                        "sql": gold(layout, i),
                        "contract": {
                            "numerator": METRICS[i][0],
                            "denominator": METRICS[i][1],
                            "bounds": "all logged runs",
                            "ties": "return every setting",
                            "empty": None,
                        },
                    }
                )
    rng.shuffle(tasks)
    dump_rows(root / "tasks.jsonl", tasks)
    dump_rows(root / "prompts.jsonl", [{"id": t["id"], "messages": messages(t)} for t in tasks])


def grade(root, path):
    tasks = rows(root / "tasks.jsonl")
    predictions = verify(tasks, rows(path))
    result = score(root, tasks, predictions)
    groups = {}
    for t, detail in zip(tasks, result["details"], strict=True):
        layout, _, topic = t["pair"].split("-")
        key = f"{layout}-{topic}"
        groups[key] = groups.get(key, True) and detail["status"] == "correct"
    result["both_wordings"] = groups
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    if args.predictions:
        sys.stdout.write(json.dumps(grade(args.root, args.predictions), indent=2) + "\n")
    else:
        build(args.root)
