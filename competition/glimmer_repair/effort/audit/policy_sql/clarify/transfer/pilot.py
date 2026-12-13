"""Produce an offline pilot and independently rescore volunteer-supplied replies."""

import argparse
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

from ....witness.scope_score import read
from ..probe import choose, retain, signatures, winner
from .design import prompts

HERE = Path(__file__).resolve().parent
MODEL = "variety-41"
VERSION = "one-example-v1"


def keys():
    rows = [f"transfer/0/{m}/{2 * j + (j + m) % 2}/{j % 2}" for j in range(2, 8) for m in range(2)]
    random.Random(451).shuffle(rows)
    return rows


def cases():
    root = HERE / "results"
    report = json.loads((root / "report.json").read_text())[MODEL]
    texts = {p["id"]: p["messages"][0]["content"].split("Now answer this request. ")[1] for p in prompts()}
    outputs = {p["id"]: p["output"] for p in read(root / (MODEL + ".jsonl"))}
    rows = []
    for k in keys():
        choice = report["choices"][k]
        answers = {i: outputs[k.replace("transfer/0/", f"transfer/{i}/")] for i in "012"}
        examples, votes = signatures(texts[k], answers)
        index = choose(votes)

        def status(pick, k=k):
            if pick is None:
                return "declined"
            return "correct" if report["outcomes"][k][pick]["passed"] else "wrong"

        options = []
        expected = None
        if index is not None:
            recorded = choice["example"]
            if [list(v) for v in examples[index]] != recorded["attempts"]:
                raise ValueError("Probe mismatch")
            expected = recorded["reply"]
            for value in sorted({v[index] for v in votes.values()}):
                pick = winner(retain(votes, index, value), answers)
                options.append({"value": value, "status": status(pick), "sql": answers[pick]})
        rows.append(
            {
                "id": k,
                "question": texts[k],
                "attempts": None if index is None else examples[index],
                "expected": expected,
                "options": options,
                "vote": status(choice["vote"]),
                "ideal": status(choice["active"]),
            }
        )
    return rows


def score(rows, receipt):
    if receipt.get("version") != VERSION or receipt.get("exposure") not in ("new", "seen", "unsure"):
        raise ValueError("Unknown version or exposure")
    result = {k: Counter(correct=0, wrong=0, declined=0) for k in ("vote", "human", "ideal")}
    exact = 0
    asked = 0
    for row, reply in zip(rows, receipt["replies"], strict=True):
        value = reply["value"]
        if reply["id"] != row["id"] or type(reply["seconds"]) is not int or reply["seconds"] < 0:
            raise ValueError("Invalid record")
        if value is not None and (type(value) is not int or abs(value) > 10**12 or row["attempts"] is None):
            raise ValueError("Expected an integer or null")
        asked += row["attempts"] is not None
        exact += value is not None and math.isclose(value, row["expected"], rel_tol=0, abs_tol=0)
        selected = next((v["status"] for v in row["options"] if v["value"] == value), "declined")
        for name, status in [("human", selected), ("vote", row["vote"]), ("ideal", row["ideal"])]:
            result[name][status] += 1
    return {"exposure": receipt["exposure"], "asked": asked, "exact": exact, "outcomes": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build", "score"])
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    rows = cases()
    if args.action == "build":
        payload = json.dumps({"version": VERSION, "rows": rows}, allow_nan=False).replace("<", "\\u003c")
        with args.file.open("x") as out:
            out.write((HERE / "pilot.html").read_text().replace("/*DATA*/null", payload))
    else:
        sys.stdout.write(json.dumps(score(rows, json.loads(args.file.read_text())), indent=2) + "\n")


if __name__ == "__main__":
    main()
