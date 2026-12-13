"""Evaluate every frozen model under both interfaces using isolated SQLite."""

import json
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .....evaluate import unwrap
from ..language import compile_query
from ..score import evaluate, read
from .design import ARMS, LAYOUT, prompts, suite


def convert(key, text):
    sql = unwrap(text)
    if key.startswith("raw/"):
        return sql
    try:
        return compile_query(LAYOUT, sql)
    except ValueError:
        return None


def summarize(details, arm):
    rows = {k: v for k, v in details.items() if k.startswith(arm + "/")}
    good = {k for k, v in rows.items() if v["passed"]}
    pairs = [
        (m, j)
        for m in range(2)
        for j in range(4)
        if all(f"{arm}/0/{m}/{2 * j + s}/{w}" in good for s in (0, 1) for w in (0, 1))
    ]
    return {
        "pairs": len(pairs),
        "solved": pairs,
        "single": len(good),
        "totals": dict(sum((Counter(v["counts"]) for v in rows.values()), Counter())),
    }


def run(folder):
    weights = {}
    for seed in (41, 42, 43):
        saved = json.loads((folder.parents[1] / "results" / str(seed) / "weights.json").read_text())
        weights.update({f"{a}-{seed}": saved[a] for a in ARMS})
    if json.loads((folder / "weights.json").read_text()) != weights or read(folder / "prompts.jsonl") != prompts():
        raise ValueError("Changed weights or questions")
    outputs = {}
    for name in ["base", *weights]:
        rows = read(folder / (name + ".jsonl"))
        if [r["id"] for r in rows] != [p["id"] for p in prompts()]:
            raise ValueError(name)
        outputs[name] = {r["id"]: convert(r["id"], r["output"]) for r in rows}
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        tests = suite(Path(tmp))
        suites = {(arm, 0): tests for arm in ARMS}
        jobs = list(dict.fromkeys(item for items in outputs.values() for item in items.items()))
        scores = dict(zip(jobs, pool.map(lambda item: evaluate(suites, item), jobs), strict=True))
    result = {}
    for name, items in outputs.items():
        details = {k: scores[k, v] for k, v in items.items()}
        result[name] = {**{a: summarize(details, a) for a in ARMS}, "details": details}
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2, allow_nan=False) + "\n")
