"""Exploratory replay after discovering that the original sample balanced every task."""

import json
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import data, fixtures, score


def run(folder, metr):
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        root = Path(tmp)
        data.build(root / "build", [])
        arms, _ = score.load(folder, score.read(root / "build/prompts.jsonl"))
        capped = list(fixtures.historical(metr))
        full = list(fixtures.historical(metr, cap=None))
        sizes = Counter()
        for small, large in zip(capped, full, strict=True):
            for a, b in zip(small, large, strict=True):
                if any(len(x) != 4 or x != y[:4] for x, y in zip(a, b, strict=True)):
                    raise ValueError("Unexpected sample drift")
                sizes[tuple(sorted(set(map(len, b))))] += 1
        suites = {("history", "2"): fixtures.suite(root, data.TEST[2], "historical", full)}
        queries = {
            n: {k: v for k, v in score.keys(rows).items() if k.startswith("history/")} for n, rows in arms.items()
        }
        jobs = sorted({item for rows in queries.values() for item in rows.items()})
        results = dict(zip(jobs, pool.map(lambda item: score.evaluate(suites, item), jobs), strict=True))
        reports = {}
        for name, items in queries.items():
            report = score.policy_report(items, results)
            del report["retry"]
            reports[name] = report
        return {"attempt_counts": {str(k): v for k, v in sorted(sizes.items())}, "models": reports}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1]), Path(sys.argv[2])), indent=2) + "\n")
