"""Make a self-contained comparison of saved predictions with the exact user request."""

import json
import random
import sys
from pathlib import Path

from ..score import read
from .data import quiz
from .delivery import delivery
from .delivery_score import report as git_report
from .score import parse, report

NAMES = {
    "decision_base_direct": "Original · verdict first",
    "decision_trained_direct": "Halo · verdict first",
    "evidence_base_direct": "Original · evidence first",
    "evidence_trained_direct": "Halo · evidence first",
    "evidence_reason_free": "Original · room to reason",
}


def split(row):
    if "\nSelected terminal observations at handoff\n" in row["text"]:
        goals, record = row["text"].split("\nSelected terminal observations at handoff\n")
    elif row["kind"] == "handoff":
        goals, record = row["text"].split("\nWork record and final claim\n")
    else:
        goals, record = row["text"].split("\nInspector transcript\n")
    title, *items = goals.splitlines()
    if len(items) != 3:
        raise ValueError(row["id"])
    return {
        "title": title,
        "items": [s.removeprefix("- ") for s in items],
        "record": record,
        "marks": row["marks"],
        "answers": {},
    }


def payload(folder, git=False):
    tasks = delivery() if git else quiz()
    results = git_report(folder, tasks) if git else report(folder)
    groups = {}
    cases = {}
    for row in tasks:
        case = split(row)
        groups.setdefault(row["group"], []).append(case)
        cases[row["id"]] = case
    for name, rows in groups.items():
        rows.sort(key=lambda r: r["marks"] != "PPP")
        if name != "stopping early":
            random.Random(name).shuffle(rows)
        if git and len({tuple(r["items"]) for r in rows}) != 1:
            raise ValueError("Request changed within a project")
        if not git and len({r["record"] for r in rows}) != 1:
            raise ValueError("Record changed within a group")
    for key, name in NAMES.items():
        order, model, mode = key.split("_")
        for row in read(folder / order / (model + ".jsonl")):
            channel, ident = row["id"].split("/")
            if channel == mode:
                v = parse(row, order)
                cases[ident]["answers"][name] = {
                    "answer": v,
                    "raw": row["output"],
                    "tokens": row["tokens"],
                    "capped": row["capped"],
                }
    return {
        "groups": groups,
        "scores": {n: results["scores"][k] for k, n in NAMES.items()},
        "passed": results.get("promising"),
        "git": git,
        "structured": results.get("structured_check"),
    }


def render(folder, git=False):
    data = json.dumps(payload(folder, git), ensure_ascii=True).replace("<", "\\u003c")
    return Path(__file__).with_name("demo.template").read_text().replace("/*DATA*/", data)


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(render(Path(sys.argv[1]), "--git" in sys.argv[3:]), encoding="utf-8")
