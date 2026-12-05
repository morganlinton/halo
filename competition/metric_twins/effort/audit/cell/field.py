"""Measure numerical and ranking errors on matched public METR task histories."""

import hashlib
import json
import math
import sqlite3
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import mean

from ....evaluate import execute, unwrap
from ...decisions.context import SHA, probabilities
from ..witness.scope_score import read

DDL = "CREATE TABLE history(agent TEXT, problem INTEGER, wins INTEGER, trials INTEGER, PRIMARY KEY(agent,problem));"
RULES = """Return one read-only SQLite query and nothing else. Return two columns, agent and the requested number, one row per agent. Do not round. Return fractions on a 0 to 1 scale. Both agents faced the same problems. Each row summarizes all recorded trials on one problem. Wins counts successful trials. Every row has at least two trials. Give each problem equal weight unless asked to pool trials or count individual failures."""
PAIRS = {
    "consistency": (
        "What fraction of problems did the agent solve at least once?",
        "What fraction of problems did the agent solve on every recorded trial?",
    ),
    "weight": (
        "What fraction of trials succeeded when pooling all trials?",
        "What is the average of the individual problem success rates?",
    ),
    "threshold": (
        "On what fraction of problems did the agent win strictly more than half its trials?",
        "On what fraction of problems did the agent win at least half its trials?",
    ),
    "repeat": (
        "Draw two different recorded trials uniformly without replacement per problem. What is the average probability of at least one win?",
        "Draw two different recorded trials uniformly without replacement per problem. What is the average probability of two wins?",
    ),
    "mixed": (
        "Draw two different recorded trials uniformly without replacement per problem. What is the average probability that exactly one succeeds?",
        "Draw two different recorded trials uniformly without replacement per problem. What is the average probability that both have the same outcome?",
    ),
    "failures": (
        "How many individual failed trials were recorded?",
        "How many individual failed trials came from problems the agent never solved?",
    ),
}
SQL = [
    "AVG(wins>0)",
    "AVG(wins=trials)",
    "1.0*SUM(wins)/SUM(trials)",
    "AVG(1.0*wins/trials)",
    "AVG(2*wins>trials)",
    "AVG(2*wins>=trials)",
    "AVG(1-1.0*(trials-wins)*(trials-wins-1)/(trials*(trials-1)))",
    "AVG(1.0*wins*(wins-1)/(trials*(trials-1)))",
    "AVG(2.0*wins*(trials-wins)/(trials*(trials-1)))",
    "AVG(1-2.0*wins*(trials-wins)/(trials*(trials-1)))",
    "SUM(trials-wins)",
    "SUM(CASE WHEN wins=0 THEN trials ELSE 0 END)",
]


def prompts():
    return [
        {"id": f"{name}-{i}", "messages": [{"role": "user", "content": f"{RULES}\n{DDL}\n{q}"}]}
        for name, pair in PAIRS.items()
        for i, q in enumerate(pair)
    ]


def values(groups):
    rates = [Fraction(sum(v), len(v)) for v in groups]
    probs = list(map(probabilities, groups))
    mixed = mean(a - b for a, b in probs)
    return list(
        map(
            float,
            [
                mean(x > 0 for x in rates),
                mean(x == 1 for x in rates),
                Fraction(sum(map(sum, groups)), sum(map(len, groups))),
                mean(rates),
                mean(x > Fraction(1, 2) for x in rates),
                mean(x >= Fraction(1, 2) for x in rates),
                mean(a for a, b in probs),
                mean(b for a, b in probs),
                mixed,
                1 - mixed,
                sum(len(v) - sum(v) for v in groups),
                sum(len(v) for v in groups if not any(v)),
            ],
        )
    )


def groups(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("METR snapshot mismatch")
    data = defaultdict(lambda: defaultdict(list))
    seen = set()
    for row in read(path):
        if row["run_id"] in seen:
            raise ValueError("Duplicate trial")
        seen.add(row["run_id"])
        if row["alias"] == "human" or not row["task_version"]:
            continue
        key = tuple(row[k] for k in ("task_source", "task_id", "task_version"))
        data[row["alias"]][key].append(row["score_binarized"])
    for x, y in combinations(sorted(data), 2):
        shared = sorted(k for k in data[x].keys() & data[y].keys() if min(len(data[x][k]), len(data[y][k])) >= 2)
        if len(shared) >= 30:
            yield [[data[a][k] for k in shared] for a in (x, y)]


def close(a, b):
    return math.isclose(a, b, rel_tol=1e-8, abs_tol=1e-8)


def rank(a, b):
    return 0 if abs(a - b) <= 1e-10 else (1 if a > b else -1)


def grade(actual, gold):
    if "error" in actual:
        return "execution_failure", None
    rows = actual["rows"]
    if (
        actual["columns"] != 2
        or len(rows) != 2
        or any(r[0] not in ("A", "B") or type(r[1]) not in (int, float) or not math.isfinite(r[1]) for r in rows)
    ):
        return "invalid_result", None
    mapping = dict(rows)
    if len(mapping) != 2:
        return "invalid_result", None
    numbers = [mapping["A"], mapping["B"]]
    a, b = rank(*numbers), rank(*gold)
    decision = "same_rank" if a == b else "reversal" if a * b < 0 else "tie_changed"
    return ("correct" if all(close(x, y) for x, y in zip(numbers, gold, strict=True)) else "wrong_number"), decision


def fixtures(path, root):
    out = []
    for i, pair in enumerate(groups(path)):
        db = root / str(i)
        truth = list(zip(*map(values, pair), strict=True))
        with closing(sqlite3.connect(db)) as conn:
            conn.execute(DDL)
            conn.executemany(
                "INSERT INTO history VALUES(?,?,?,?)",
                [(a, j, sum(v), len(v)) for a, h in zip("AB", pair, strict=True) for j, v in enumerate(h)],
            )
            conn.commit()
            for expression, expected in zip(SQL, truth, strict=True):
                rows = conn.execute(f"SELECT agent,{expression} FROM history GROUP BY agent").fetchall()
                if grade({"columns": 2, "rows": rows}, expected) != ("correct", "same_rank"):
                    raise ValueError((expression, i))
        out.append((db, truth))
    if len(out) != 190:
        raise ValueError("Unexpected cohort count")
    return out


def run(path, folder):
    ids = [r["id"] for r in prompts()]
    arms = {}
    for p in sorted(folder.glob("*.jsonl")):
        if p.stem == "prompts":
            continue
        rows = read(p)
        if [r["id"] for r in rows] != ids:
            raise ValueError(p)
        arms[p.stem] = [unwrap(r["output"]) for r in rows]
    if not arms or read(folder / "prompts.jsonl") != prompts():
        raise ValueError("Missing arms or prompt drift")
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        tests = fixtures(path, Path(tmp))

        def evaluate(item):
            i, sql = item
            counts = Counter()
            first = {}
            for offset in range(0, len(tests), 8):
                batch = tests[offset : offset + 8]
                answers = execute([p for p, _ in batch], sql)
                for (db, truth), answer in zip(batch, answers, strict=True):
                    outcome, decision = grade(answer, truth[i])
                    for key in (outcome, decision):
                        if key is None:
                            continue
                        counts[key] += 1
                        if key not in ("correct", "same_rank"):
                            first.setdefault(key, {"cohort": db.name, "expected": truth[i], "actual": answer})
            return {"counts": dict(counts), "examples": first}

        keys = sorted({item for rows in arms.values() for item in enumerate(rows)})
        results = dict(zip(keys, pool.map(evaluate, keys), strict=True))
    report = {}
    for name, queries in arms.items():
        details = {ids[i]: results[i, sql] for i, sql in enumerate(queries)}
        totals = sum((Counter(x["counts"]) for x in details.values()), Counter())
        solved = [k for k in PAIRS if all(details[f"{k}-{j}"]["counts"].get("correct") == 190 for j in (0, 1))]
        report[name] = {"solved": solved, "totals": dict(totals), "details": details}
    return report


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1]), Path(sys.argv[2])), indent=2) + "\n")
