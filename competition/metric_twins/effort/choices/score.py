"""Strict decision scoring with separate accounting for arithmetic and abstentions."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path


def parse(text):
    fields = text.strip().upper().split()
    if fields in (["LINK"], ["DESIGN"]):
        return tuple(fields)
    if len(fields) != 3 or fields[0] not in ("A", "B", "T"):
        return ()
    try:
        a, b = map(Decimal, fields[1:])
    except InvalidOperation:
        return ()
    return (fields[0], a, b) if a.is_finite() and b.is_finite() else ()


def grade(data, outputs):
    pred = {x["id"]: x["output"] for x in outputs}
    if len(pred) != len(outputs) or set(pred) != {x["id"] for x in data}:
        raise ValueError("Missing, repeated or extra prediction")
    counts = defaultdict(Counter)
    pairs = defaultdict(list)
    for row in data:
        key = row["id"]
        true = parse(row["answer"])
        got = parse(pred[key])
        correct = got == true
        decision = got[:1] == true[:1]
        error = (
            "correct"
            if correct
            else "format"
            if not got
            else "numbers"
            if decision
            else "unneeded_request"
            if len(got) == 1 and len(true) == 3
            else "missing_evidence"
            if len(true) == 1
            else "wrong_choice"
        )
        pairs[key.rsplit("-", 1)[0]].append((correct, decision, row["flip"]))
        for group in ["all", row["family"]]:
            c = counts[group]
            c[error] += 1
            c["questions"] += 1
            c["decision"] += decision
            c["unsupported_numeric"] += len(true) == 1 and len(got) == 3
    for key, v in pairs.items():
        if len(v) != 2:
            raise ValueError("Incomplete pair")
        for group in ["all", key.split("-")[0]]:
            c = counts[group]
            c["pairs"] += 1
            c["both_exact"] += all(x[0] for x in v)
            c["both_choices"] += all(x[1] for x in v)
            if v[0][2]:
                c["reversals"] += 1
                c["reversal_choices"] += all(x[1] for x in v)
    return dict(counts)


def read(path):
    return [json.loads(x) for x in path.read_text().splitlines()]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("gold", type=Path)
    p.add_argument("outputs", nargs="+", type=Path)
    args = p.parse_args()
    sys.stdout.write(json.dumps({f.stem: grade(read(args.gold), read(f)) for f in args.outputs}, indent=2) + "\n")
