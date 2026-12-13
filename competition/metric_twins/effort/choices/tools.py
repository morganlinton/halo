"""A closed calculator menu. Execution receives only the selected action and displayed records."""

import argparse
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

from .build import SYSTEM, answer, encode, generate, prompt
from .score import grade, parse, read

MENU = """Pick one operation for a calculator. Return its exact name alone. Choose the operation that answers the question. Request missing evidence when the calculation is unsupported.
ANY: share of items with one or more passes
BOTH: share of items with two passes
RUN: individual attempt success rate
POOL: combined success rate across difficulty groups
EQUAL: mean of the two difficulty-specific rates
YIELD: expected completions without a price restriction
CAP: expected completions after enforcing the spending limit
OBSERVED: historical acceptance percentage
EFFECT: estimate intervention rates using a randomized comparison
LINK: request linked item outcomes
DESIGN: request evidence identifying the intervention effect"""
ACTIONS = {
    "retry": ("ANY", "BOTH"),
    "mix": ("POOL", "EQUAL"),
    "budget": ("YIELD", "CAP"),
    "missing": ("RUN", "BOTH"),
    "cause": ("OBSERVED", "EFFECT"),
}
ALT = {
    "retry": (
        "We can live with a flaky fix. Which setting got more of the backlog green at least once, proportionally?",
        "I need the fix to survive the rerun as well as the initial check. Compare that fraction.",
    ),
    "mix": (
        "If I pick a logged item uniformly, where was it more likely to pass?",
        "Tomorrow easy and hard work will arrive in equal measure. Compare projected pass rates assuming the rates within queues hold.",
    ),
    "budget": (
        "Finance lifted the ceiling. How many fixes should each proposal deliver?",
        "Finance will reject any proposal that overspends. Rank the remaining ones by expected fixes.",
    ),
    "missing": (
        "Each execution consumes one runner slot. What proportion of slots went green?",
        "Which fraction of the backlog stayed green across the two checks?",
    ),
    "cause": (
        "For the retrospective, just compare what proportion was accepted in each arm.",
        "For the rollout, estimate what percentage would be accepted if everyone were assigned each option.",
    ),
}


def target(row):
    if row["answer"] in ("LINK", "DESIGN"):
        return row["answer"]
    return ACTIONS[row["family"]][int(row["id"][-1])]


def swap(body):
    lines = body.splitlines()
    a, b = lines[-3:-1]
    if not a.startswith("A ") or not b.startswith("B "):
        raise ValueError("Expected A then B")
    lines[-3:-1] = ["A" + b[1:], "B" + a[1:]]
    return "\n".join(lines)


def messages(row, alt=False):
    context, note, a, b, q = row["body"].splitlines()[-5:]
    if alt:
        q = ALT[row["family"]][int(row["id"][-1])]
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": "\n".join([MENU, context, note, a, b, q])},
    ]


def execute(action, lines):
    def nums(x):
        return list(map(int, re.findall(r"\d+", x)))

    note, *records = lines
    if action in ("LINK", "DESIGN"):
        return action
    values = []
    for record in records:
        if "outcomes by item" in record and action in ("ANY", "BOTH", "RUN"):
            bits = re.findall("[01]{2}", record)
            successes = (
                [int(x) for pair in bits for x in pair]
                if action == "RUN"
                else [(min if action == "BOTH" else max)(x) == "1" for x in bits]
            )
            value = Fraction(100 * sum(successes), len(successes))
        elif "identities unavailable" in record and action == "RUN":
            value = Fraction(50 * sum(nums(record)), nums(note)[0])
        elif "disjoint" in note and action in ("POOL", "EQUAL"):
            a, n, b, m = nums(record)
            value = Fraction(100 * (a + b), n + m) if action == "POOL" else Fraction(50 * (a * m + b * n), n * m)
        elif "Total cap" in note and action in ("CAP", "YIELD"):
            n, m, cap = nums(note)
            c, p, d, q = nums(record)
            value = -1 if action == "CAP" and n * c + m * d > cap else Fraction(n * p + m * q, 100)
        elif "accepted" in record and (action == "OBSERVED" or (action == "EFFECT" and "randomized trial" in note)):
            a, n = nums(record)
            value = Fraction(100 * a, n)
        else:
            return ""
        values.append(value)
    return answer(values)


def prepare(root):
    root.mkdir(parents=True, exist_ok=False)
    for arm, rows in generate():
        if arm == "sealed":
            continue
        if arm == "dev":
            prompts = []
            for x in rows:
                for tag, turns in [
                    ("swap", prompt({**x, "body": swap(x["body"])})),
                    ("menu", messages(x)),
                    ("alt", messages(x, True)),
                ]:
                    prompts.append({"id": tag + "/" + x["id"], "messages": turns})
            (root / "menu.jsonl").write_bytes(encode(x for x in prompts if not x["id"].startswith("swap/")))
            (root / "swap.jsonl").write_bytes(
                encode({**x, "id": x["id"].split("/", 1)[1]} for x in prompts if x["id"].startswith("swap/"))
            )
        else:
            (root / (arm + ".jsonl")).write_bytes(
                encode({"messages": messages(x) + [{"role": "assistant", "content": target(x)}]} for x in rows)
            )


def index(path):
    rows = read(path)
    out = {r["id"]: r["output"] for r in rows}
    if len(out) != len(rows):
        raise ValueError("Duplicate ID")
    return out


def evaluate(original, results):
    data = dict(generate())["dev"]
    report = {}
    for name in ("strong", "ordinary", "contrast"):
        direct = index(original / (name + ".jsonl"))
        flipped = index(results / (name + "-swap.jsonl"))
        winners = consistent = correct = 0
        if set(direct) != set(flipped) or set(direct) != {r["id"] for r in data}:
            raise ValueError("Bad swap IDs")
        for x in data:
            gold = parse(x["answer"])[0]
            if gold not in ("A", "B"):
                continue
            winners += 1
            a = parse(direct[x["id"]])[:1]
            b = parse(flipped[x["id"]])[:1]
            consistent += {a, b} == {("A",), ("B",)}
            correct += a == (gold,) and b == ("B" if gold == "A" else "A",)
        report[name + "-swap"] = {"unique_winners": winners, "flipped_choice": consistent, "both_correct": correct}
    for name in ("base", "ordinary", "contrast"):
        out = index(results / (name + "-tools.jsonl"))
        if set(out) != {tag + "/" + r["id"] for tag in ("menu", "alt") for r in data}:
            raise ValueError("Bad menu IDs")
        for tag in ("menu", "alt"):
            predictions = []
            mistakes = Counter()
            for x in data:
                action = out[tag + "/" + x["id"]].strip().upper()
                value = execute(action, x["body"].splitlines()[-4:-1])
                if action != target(x):
                    mistakes[target(x) + " -> " + action] += 1
                    value = ""
                predictions.append({"id": x["id"], "output": value})
            report[name + "-" + tag] = grade(data, predictions)
            report[name + "-" + tag]["wrong_operations"] = dict(mistakes)
        failed = {
            x["id"].rsplit("-", 1)[0]
            for x in data
            if any(out[tag + "/" + x["id"]].strip().upper() != target(x) for tag in ("menu", "alt"))
        }
        report[name + "-both-wordings"] = {
            "correct_pairs": len(data) // 2 - len(failed),
            "failed_pairs": sorted(failed),
        }
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--original", type=Path)
    a = p.parse_args()
    if a.original:
        sys.stdout.write(json.dumps(evaluate(a.original, a.root), indent=2) + "\n")
    else:
        prepare(a.root)
