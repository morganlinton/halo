"""Fixed transfer prompts for the prospective routing check."""

import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from ......generate import dump_rows
from ....log_sweep.six.fresh.design import RULE

DDL = {
    "invoice": "CREATE TABLE ledger(cents INTEGER, iteration INTEGER, project TEXT, agent TEXT, reasoning TEXT, defect TEXT, checks TEXT, disposition TEXT);",
    "catalog": "CREATE TABLE profiles(profile_id INTEGER PRIMARY KEY, project TEXT, agent TEXT, reasoning TEXT); CREATE TABLE runs(profile_id INTEGER REFERENCES profiles(profile_id), defect TEXT, iteration INTEGER, checks TEXT, disposition TEXT, cents INTEGER);",
}
TEXT = [
    (
        "How many defects went red initially but ended green?",
        "Tally fixes that needed at least two attempts before clearing checks.",
    ),
    (
        "How many defects went red initially but ended green and were merged?",
        "Tally merged fixes that needed at least two attempts before clearing checks.",
    ),
    (
        "What proportion of green defects made it through review?",
        "Among issues with successful tests, give merges divided by issues.",
    ),
    (
        "What proportion of all worked defects made it through review?",
        "Among issues with any attempt, give merges divided by issues.",
    ),
    (
        "How expensive was an initial attempt on average in cents?",
        "Average the charge in cents over just the first runs.",
    ),
    (
        "How expensive was a noninitial attempt on average in cents?",
        "Average the charge in cents over individual runs numbered two or higher.",
    ),
    (
        "Spread only the red test charges over the merged defects. How many cents per merge?",
        "Sum cents for failed checks and divide by the number of merged issues.",
    ),
    (
        "Spread all charges except those of merged runs over the merged defects. How many cents per merge?",
        "Sum cents for failed checks and rejected green patches and divide by the number of merged issues.",
    ),
]


def prompts():
    intro = RULE.replace("For repository zephyr-1 output model, effort and the requested value in that order. ", "")
    context = "project identifies the repository, agent the model, reasoning the effort, defect the issue, iteration the attempt number, checks the CI result and disposition the review."
    end = "Filter to repository 'zephyr-1'. Return exactly three columns in order (model, effort, requested value). Do not output the repository. Include every observed model and effort setting in this repository even when nothing succeeded."
    return [
        {
            "id": f"{layout}/{n}/{j}",
            "messages": [{"role": "user", "content": "\n\n".join((intro, ddl, context, q, end))}],
        }
        for layout, ddl in DDL.items()
        for n, pair in enumerate(TEXT, 8)
        for j, q in enumerate(pair)
    ]


def write(path, layout, rows):
    with closing(sqlite3.connect(path)) as db:
        db.executescript(DDL[layout])
        ids = {}
        for r, m, e, k, n, ok, yes, c in rows:
            result = "green" if ok else "red"
            decision = ("merged" if yes else "rejected") if ok else None
            if layout == "invoice":
                db.execute("INSERT INTO ledger VALUES(?,?,?,?,?,?,?,?)", (c, n, r, m, e, k, result, decision))
            else:
                key = r, m, e
                if key not in ids:
                    ids[key] = len(ids) + 1
                    db.execute("INSERT INTO profiles VALUES(?,?,?,?)", (ids[key], *key))
                db.execute("INSERT INTO runs VALUES(?,?,?,?,?,?)", (ids[key], k, n, result, decision, c))
        db.commit()


if __name__ == "__main__":
    dump_rows(Path(sys.argv[1]), prompts())
