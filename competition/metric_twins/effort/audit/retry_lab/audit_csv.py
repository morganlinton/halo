"""Check how pooling attempt pairs changes a retry decision. Python standard library only."""

import argparse
import csv
import json
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

FIELDS = ["agent", "task", "attempt", "passed", "tokens"]


def groups(stream):
    reader = csv.reader(stream, strict=True)
    if next(reader, None) != FIELDS:
        raise ValueError("Expected " + ",".join(FIELDS))
    seen = set()
    rows = defaultdict(list)
    for i, row in enumerate(reader, 2):
        if len(row) != 5 or any(not v or v.strip() != v for v in row):
            raise ValueError(f"Invalid or missing field on record {i}")
        agent, task, attempt, passed, tokens = row
        key = agent, task, attempt
        if key in seen or passed not in ("0", "1") or not tokens.isascii() or not tokens.isdigit() or int(tokens) <= 0:
            raise ValueError(f"Duplicate attempt, invalid outcome or invalid token count on record {i}")
        seen.add(key)
        rows[agent, task].append((int(passed), int(tokens)))
    if not rows or any(len(v) < 2 for v in rows.values()):
        raise ValueError("Supply at least two distinct attempts per observed agent and task. No rows were dropped.")
    return rows


def moments(attempts):
    # Each possible second attempt can follow every failure except itself.
    n = len(attempts)
    wins = sum(ok for ok, _ in attempts)
    misses = n - wins
    pairs = n * (n - 1)
    cost = sum(tokens * (misses - (1 - ok)) for ok, tokens in attempts)
    return pairs, Fraction(misses * wins, pairs), Fraction(cost, pairs)


def report(stream, budget):
    if budget <= 0:
        raise ValueError("Budget must be positive")
    agents = defaultdict(list)
    for (agent, task), attempts in groups(stream).items():
        agents[agent].append((task, *moments(attempts)))
    results = []
    for agent, rows in sorted(agents.items()):
        total = sum(n for _, n, _, _ in rows)
        count = len(rows)
        equal = sum(p for _, _, p, _ in rows) / count
        pooled = sum(n * p for _, n, p, _ in rows) / total
        cost = sum(c for _, _, _, c in rows) / count
        results.append(
            {
                "agent": agent,
                "extra_tokens_per_incoming_task": float(cost),
                "equal_task_rescue": float(equal),
                "pooled_rescue": float(pooled),
                "equal_task_decision": "retry" if budget * equal > cost else "stop",
                "pooled_rate_decision": "retry" if budget * pooled > cost else "stop",
                "decision_changes": (budget * equal > cost) != (budget * pooled > cost),
                "tasks": [
                    {
                        "task": task,
                        "ordered_pairs": n,
                        "equal_weight": 1 / count,
                        "pooled_weight": n / total,
                        "rescue": float(p),
                        "extra_tokens": float(c),
                    }
                    for task, n, p, c in sorted(rows)
                ],
            }
        )
    return {"tokens_per_extra_solve": budget, "agents": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--budget", required=True, type=int, help="Tokens worth spending per extra solve")
    args = parser.parse_args()
    try:
        with args.csv_file.open(encoding="utf-8-sig", newline="") as stream:
            result = report(stream, args.budget)
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    sys.stdout.write(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
