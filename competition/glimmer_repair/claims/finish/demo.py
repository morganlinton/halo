"""Make a self-contained comparison of saved predictions with the exact user request."""

import json
import random
import sys
from pathlib import Path

from ..score import read
from .data import quiz
from .delivery import delivery
from .delivery_score import report as git_report
from .field import field
from .field_score import report as field_report
from .repair import repair
from .score import parse, report
from .transfer_score import measure

NAMES = {
    "decision_base_direct": "Original · verdict first",
    "decision_trained_direct": "Halo · verdict first",
    "evidence_base_direct": "Original · evidence first",
    "evidence_trained_direct": "Halo · evidence first",
    "evidence_reason_free": "Original · room to reason",
}


def split(row):
    if row["kind"] == "repair":
        goals, record = row["text"].split("\nObserved on the submitted program\n")
    elif row["kind"] == "field":
        goals, record = row["text"].split("\nIndependent notes\n")
    elif "\nSelected terminal observations at handoff\n" in row["text"]:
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


def payload(folder, git=False, stories=False, executed=False):
    names = NAMES
    if executed:
        tasks = repair()
        names = {
            "evidence_base_direct": "Original · short",
            "evidence_trained_direct": "Halo · varied practice",
            "evidence_reason_free": "Original · room to reason",
        }
        results = {"scores": {}}
    elif stories:
        tasks = field()
        names = {
            "evidence_base_direct": "Original · short",
            "evidence_previous_direct": "Halo · job lists",
            "evidence_trained_direct": "Halo · varied practice",
            "evidence_reason_free": "Original · room to reason",
        }
        results = field_report(folder)
        results["scores"] = {"evidence_" + k: {"all": v} for k, v in results["scores"].items()}
    else:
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
        if stories and name == "permissions":
            rows.sort(key=lambda r: {"PUP": 0, "PFP": 1, "PPP": 2}[r["marks"]])
        elif name != "stopping early":
            random.Random(name).shuffle(rows)
        if (git or stories) and len({tuple(r["items"]) for r in rows}) != 1:
            raise ValueError("Request changed within a project")
        if not (git or stories) and len({r["record"] for r in rows}) != 1:
            raise ValueError("Record changed within a group")
    for key, name in names.items():
        order, model, mode = key.split("_")
        if executed:
            replies = [
                r
                for r in read(folder / (model + ".jsonl"))
                if r["id"].split("/")[1] in cases and r["id"].startswith(mode + "/")
            ]
            results["scores"][key] = {"all": measure(tasks, replies, mode)}
        else:
            replies = read(folder / order / (model + ".jsonl"))
        for row in replies:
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
        "scores": {n: results["scores"][k] for k, n in names.items()},
        "passed": results.get("promising"),
        "git": git,
        "stories": stories,
        "executed": executed,
        "structured": results.get("structured_check"),
    }


def render(folder, git=False, stories=False, executed=False):
    data = json.dumps(payload(folder, git, stories, executed), ensure_ascii=True).replace("<", "\\u003c")
    return Path(__file__).with_name("demo.template").read_text().replace("/*DATA*/", data)


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(
        render(Path(sys.argv[1]), "--git" in sys.argv[3:], "--field" in sys.argv[3:], "--repair" in sys.argv[3:]),
        encoding="utf-8",
    )
