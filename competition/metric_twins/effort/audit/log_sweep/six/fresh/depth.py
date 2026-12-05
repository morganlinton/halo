"""Enumerate two-setting histories and find counterexamples to archived predictions."""

import hashlib
import itertools
import json
import math
import random
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ......evaluate import equivalent, execute, reference, unwrap
from .design import DDL, STATES, answers, reference_sql, write
from .score import load

STEPS = list(itertools.product((0, 1), STATES))
PATTERNS = [v for n in range(1, 7) for v in itertools.combinations_with_replacement(STEPS, n)]


def history(i):
    rng = random.Random(f"depth/1/{i}")
    settings = [("A", "low"), [("A", "high"), ("B", "low"), ("B", "high")][i % 3]]
    rows = [("archive", "A", "low", "0", 1, 1, 1, 101)]
    count = Counter()
    for j, (first, yes) in PATTERNS[i]:
        for turn in range(1, (first or 3) + 1):
            rows.append(
                (
                    "zephyr-1",
                    *settings[j],
                    str(count[j]),
                    turn,
                    int(turn == first),
                    int(turn == first and yes),
                    rng.choice([1, 7, 13, rng.randint(1, 5000)]),
                )
            )
        count[j] += 1
    rng.shuffle(rows)
    return rows


def batch(root, layout, ids, jobs, pool):
    paths = []
    gold = []
    for i in ids:
        rows = history(i)
        p = root / str(i)
        write(p, layout, rows)
        paths.append(p)
        expected = [{"columns": 3, "rows": v} for v in answers(rows)]
        for n, g in enumerate(expected):
            if not equivalent(reference(p, reference_sql(layout, n)), g, False):
                raise ValueError((layout, i, n))
        gold.append(expected)

    def score(job):
        n, sql = job
        actual = []
        for j in range(0, len(paths), 8):
            actual.extend(execute(paths[j : j + 8], sql))
        out = defaultdict(Counter)
        first = None
        for i, result, expected in zip(ids, actual, gold, strict=True):
            reason = "error" if "error" in result else "match" if equivalent(result, expected[n], False) else "wrong"
            out[str(len(PATTERNS[i]))][reason] += 1
            if reason != "match" and first is None:
                first = {"index": i, "expected": expected[n], "actual": result}
        return [dict(out), first]

    return list(pool.map(score, jobs))


def run(folder, scratch):
    scratch.mkdir(parents=True, exist_ok=True)
    report = json.loads((folder / "report.json").read_text())
    jobs = {layout: defaultdict(list) for layout in DDL}
    for model, v in report["models"].items():
        for r in load(folder / (model + ".jsonl")):
            key = r["id"]
            layout, n, _ = key.split("/")
            if key not in v["records"]:
                raise ValueError(key)
            jobs[layout][int(n), unwrap(r["output"])].append(model + "/" + key)
    source = Path(__file__)
    code = source.read_bytes() + source.with_name("design.py").read_bytes()
    out = {}
    digest = hashlib.sha256()
    total = 0
    with ThreadPoolExecutor(max_workers=3) as pool:
        for layout, group in jobs.items():
            sig = hashlib.sha256(code + json.dumps(list(group)).encode()).hexdigest()
            counts = [defaultdict(Counter) for _ in group]
            first = [None] * len(group)
            for start in range(0, len(PATTERNS), 64):
                ids = range(start, min(start + 64, len(PATTERNS)))
                p = scratch / f"{layout}-{start}.json"
                if not p.exists():
                    with tempfile.TemporaryDirectory() as tmp:
                        result = batch(Path(tmp), layout, ids, group, pool)
                    temp = p.with_suffix(".tmp")
                    temp.write_text(json.dumps([sig, result], sort_keys=True))
                    temp.replace(p)
                digest.update(p.read_bytes())
                saved, result = json.loads(p.read_text())
                if saved != sig or len(result) != len(group):
                    raise ValueError("Stale replay")
                for j, (data, failure) in enumerate(result):
                    if sum(sum(v.values()) for v in data.values()) != len(ids):
                        raise ValueError("Partial batch")
                    for size, v in data.items():
                        counts[j][size].update(v)
                    first[j] = first[j] or failure
                total += len(ids) * len(group)
                sys.stderr.write(f"{layout} {ids.stop}/{len(PATTERNS)} histories, {total} executions\n")
            for j, names in enumerate(group.values()):
                if any(sum(counts[j][str(n)].values()) != math.comb(13 + n, n) for n in range(1, 7)):
                    raise ValueError("Incomplete enumeration")
                for name in names:
                    out[name] = {"counts": dict(counts[j]), "first": first[j]}
    return {"per_layout": len(PATTERNS), "executions": total, "batch_sha256": digest.hexdigest(), "requests": out}


if __name__ == "__main__":
    sys.stdout.write(
        json.dumps(run(Path(sys.argv[1]), Path(sys.argv[2])), indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
