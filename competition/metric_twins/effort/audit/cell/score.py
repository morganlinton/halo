"""Replay frozen SQL on exhaustive small histories and longer synthetic histories."""

import itertools
import json
import random
import sqlite3
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

from ....evaluate import equivalent, execute, unwrap
from ..witness import prospect
from ..witness.scope_score import read
from .data import ARMS, prompts
from .design import TEST, TOPICS, check, oracle


def histories():
    yield []
    for n in (1, 2):
        yield from itertools.product(list(itertools.product((0, 1), repeat=3)), repeat=n)
    rng = random.Random(47191)
    for i in range(24):
        yield [(rng.randrange(4), rng.randrange(2), rng.randrange(2)) for _ in range(3 + i % 9)]


def combined(rows):
    groups = defaultdict(list)
    for g, a, b in rows:
        groups[g].append((a, b))
    hs = list(groups.values())
    return [
        tuple(sum(h[i] == (1, 1) for h in hs) for i in (0, -1)),
        (sum(sum(a for a, b in h) for h in hs if not any(b for a, b in h)), sum(a and not b for g, a, b in rows)),
        (
            sum(all(a for a, b in h) and any(b for a, b in h) for h in hs),
            sum(any(a for a, b in h) and all(b for a, b in h) for h in hs),
        ),
    ]


def combined_sql(domain, joined):
    t, g, i, a, b = domain
    src = f"(SELECT * FROM {t} JOIN signals USING ({i}))" if joined else t
    count = f"SELECT COUNT(*) FROM {src} WHERE "
    return [
        tuple(
            count + f"{a}=1 AND {b}=1 AND {i} IN (SELECT {fn}({i}) FROM {src} GROUP BY {g})" for fn in ("MIN", "MAX")
        ),
        (count + f"{a}=1 AND {g} NOT IN (SELECT {g} FROM {src} WHERE {b}=1)", count + f"{a}=1 AND {b}=0"),
        tuple(
            f"SELECT COUNT(*) FROM (SELECT {g} FROM {src} GROUP BY {g} HAVING MIN({x})=1 AND MAX({y})=1)"
            for x, y in ((a, b), (b, a))
        ),
    ]


def fixtures(root):
    suites = {}
    for i, domain in enumerate(TEST):
        suite = []
        for j, rows in enumerate(histories()):
            path = root / f"{i}-{j}"
            check(domain, rows, i % 2, path)
            extra = combined(rows)
            with closing(sqlite3.connect(path)) as db:
                for pair, values in zip(combined_sql(domain, i % 2), extra, strict=True):
                    for sql, value in zip(pair, values, strict=True):
                        if db.execute(sql).fetchall() != [(value,)]:
                            raise ValueError((rows, sql))
            gold = {
                f"{i}/{topic}/{s}": {"columns": 1, "rows": [[value]]}
                for topic, pair in zip(
                    (*TOPICS, "compose0", "compose1", "compose2"), oracle(rows) + extra, strict=True
                )
                for s, value in enumerate(pair)
            }
            suite.append((path, gold))
        suites[str(i)] = suite
    suites["regression"] = []
    for j, args in enumerate(prospect.truth_inputs()):
        path = root / f"r-{j}"
        gold = prospect.fixture(path, *args)
        suites["regression"].append((path, {"regression/" + k: v for k, v in gold.items()}))
    return suites


def first_failure(suite, key, sql):
    for start in range(0, len(suite), 8):
        batch = suite[start : start + 8]
        answers = execute([p for p, _ in batch], sql)
        for (path, gold), actual in zip(batch, answers, strict=True):
            if "error" in actual or not equivalent(actual, gold[key], False):
                return {"fixture": path.name, "actual": actual, "expected": gold[key]}
    return None


def summarize(results):
    sections = defaultdict(dict)
    for key, failure in results.items():
        family, rest = key.split("/", 1)
        kind = "regression" if family == "regression" else "composed" if rest.startswith("compose") else "familiar"
        names = [kind] if kind == "regression" else [kind, kind + ("-joined" if int(family) % 2 else "-flat")]
        for name in names:
            sections[name][key] = failure is None
    summary = {}
    for name, items in sections.items():
        pairs = defaultdict(list)
        for k, v in items.items():
            pairs[k[:-2]].append(v)
        if any(len(v) != 2 for v in pairs.values()):
            raise ValueError(name)
        summary[name] = {
            "correct": sum(items.values()),
            "pairs": sum(all(v) for v in pairs.values()),
            "solved": [k for k, v in pairs.items() if all(v)],
        }
    return summary


def run(root):
    expected = prompts()
    jobs = {}
    arms = {}
    stats = None
    for seed in (41, 42, 43):
        folder = root / str(seed)
        training = json.loads((folder / "training.json").read_text())
        if stats is None:
            stats = training
        if stats != training or read(folder / "prompts.jsonl") != expected:
            raise ValueError("Input drift")
        for arm in (["base"] if seed == 41 else []) + list(ARMS):
            rows = read(folder / (arm + ".jsonl"))
            if [r["id"] for r in rows] != [r["id"] for r in expected]:
                raise ValueError((arm, seed))
            name = "base" if arm == "base" else f"{arm}-{seed}"
            arms[name] = {r["id"]: unwrap(r["output"]) for r in rows}
            for item in arms[name].items():
                jobs[item] = None
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        suites = fixtures(Path(tmp))

        def evaluate(item):
            key, sql = item
            return first_failure(suites[key.split("/")[0]], key, sql)

        failures = dict(zip(jobs, pool.map(evaluate, jobs), strict=True))
    details = {name: {k: failures[k, sql] for k, sql in items.items()} for name, items in arms.items()}
    scores = {name: summarize(items) for name, items in details.items()}
    delta = [
        scores[f"expose-{s}"]["familiar"]["pairs"] - scores[f"agree-{s}"]["familiar"]["pairs"] for s in (41, 42, 43)
    ]
    return {
        "training": stats,
        "delta": delta,
        "encouraging": sum(x > 0 for x in delta) >= 2 and sum(delta) > 0,
        "scores": scores,
        "first_failure": details,
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2) + "\n")
