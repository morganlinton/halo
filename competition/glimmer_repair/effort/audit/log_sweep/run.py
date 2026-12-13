"""Stress frozen predictions on additional logs without changing the original comparison."""

import hashlib
import itertools
import json
import random
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ....evaluate import equivalent, execute, reference, unwrap
from ... import grade
from ... import workflows as w

MODELS = ["base", *(f"{a}-{s}" for s in (41, 42, 43) for a in ("vanilla", "paired"))]
STATES = [(0, 0), *itertools.product((1, 2, 3), (0, 1))]
SETTINGS = list(itertools.product(("Lime", "Lime Pro", "λ"), ("quick", "deep", "extra deep")))
SETS = [v for n in range(1, 8) for v in itertools.combinations_with_replacement(STATES, n)]
EXTRA = 1024
COUNT = len(SETS) + EXTRA


def issue(rng, repo, setting, key, state):
    win, accepted = state
    for attempt in range(1, (win or 3) + 1):
        ok = int(attempt == win)
        yield (repo, *setting, key, attempt, ok, ok * accepted, rng.choice([1, 7, 29, 101, rng.randint(1, 5000)]))


def history(repo, i):
    rng = random.Random(f"extra-logs-v1/{repo}/{i}")
    rows = []
    if i < len(SETS):
        setting = SETTINGS[i % len(SETTINGS)]
        for j, state in enumerate(SETS[i]):
            rows.extend(issue(rng, repo, setting, f"issue-{j}", state))
    else:
        for project in [repo, repo + "-old", repo.upper()][: rng.randint(1, 3)]:
            for setting in rng.sample(SETTINGS, rng.randint(1, len(SETTINGS))):
                for j in rng.sample(range(12), rng.randint(1, 10)):
                    rows.extend(issue(rng, project, setting, f"bug/{j:02d}", rng.choice(STATES)))
    rng.shuffle(rows)
    return rows


def original(root):
    w.generate(root, "test")
    path = w.HERE / "held_out"
    archive = json.loads((path / "report.json").read_text())["runs"]
    grouped = {}
    for model in MODELS:
        tasks, answers = grade.load(root, path / (model + ".jsonl"), "test")
        missed = {r["id"] for r in archive[model]["misses"]}
        if len(tasks) - len(missed) != archive[model]["answerable_single_accuracy"]["correct"]:
            raise ValueError("Incomplete original misses")
        for task in tasks:
            k = task["id"]
            if k in missed:
                continue
            group = grouped.setdefault(task["group"], {})
            group.setdefault((k, unwrap(answers[k])), []).append(model)
    return tasks, grouped


def batch(folder, layout, repo, ids, queries, pool):
    paths = []
    gold = {}
    for i in ids:
        rows = history(repo, i)
        p = folder / str(i)
        w.write_db(p, layout, rows)
        paths.append(p)
        for j, topic in enumerate(w.TOPICS):
            for side in (0, 1):
                expected = {"columns": 3, "rows": w.oracle(rows, repo, j, side)}
                if not equivalent(reference(p, w.sql(layout, repo, j, side)), expected, False):
                    raise ValueError(("Oracle disagreement", layout, repo, i, topic, side))
                gold[i, topic, str(side)] = expected

    def check(item):
        k, sql = item
        topic, side = k.split("-")[-2:]
        counts = Counter()
        first = None
        for start in range(0, len(paths), 8):
            chunk = paths[start : start + 8]
            actual = execute(chunk, sql)
            for path, value in zip(chunk, actual, strict=True):
                i = int(path.name)
                expected = gold[i, topic, side]
                reason = value.get("error") or (
                    "correct" if equivalent(value, expected, False) else "wrong_number_or_rows"
                )
                counts[reason] += 1
                if reason != "correct" and first is None:
                    first = {"index": i, "expected": expected, "actual": value}
        return {"counts": dict(counts), "first": first}

    return list(pool.map(check, queries))


def run(cache):
    cache.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tasks, groups = original(Path(tmp) / "original")
    survivors = {n: set() for n in MODELS}
    failures = {n: {} for n in MODELS}
    total = 0
    digest = hashlib.sha256()
    with ThreadPoolExecutor(max_workers=2) as pool:
        for group, queries in groups.items():
            _, layout, number = group.split("-")
            repo = f"zephyr-{int(number) + 1}"
            counts = [Counter() for _ in queries]
            first = [None for _ in queries]
            signature = hashlib.sha256(Path(__file__).read_bytes() + json.dumps(list(queries)).encode()).hexdigest()
            for start in range(0, COUNT, 64):
                ids = range(start, min(start + 64, COUNT))
                p = cache / f"{group}-{start}.json"
                if not p.exists():
                    with tempfile.TemporaryDirectory() as tmp:
                        result = batch(Path(tmp), layout, repo, ids, queries, pool)
                    pending = p.with_suffix(".tmp")
                    pending.write_text(json.dumps([signature, result], sort_keys=True))
                    pending.replace(p)
                digest.update(p.read_bytes())
                saved, result = json.loads(p.read_text())
                if saved != signature or len(result) != len(queries):
                    raise ValueError("Stale partial replay")
                for j, row in enumerate(result):
                    if sum(row["counts"].values()) != len(ids):
                        raise ValueError("Incomplete batch")
                    counts[j].update(row["counts"])
                    first[j] = first[j] or row["first"]
                total += len(ids) * len(queries)
                sys.stderr.write(f"{group} {ids.stop}/{COUNT} histories, {total} query executions\n")
            for j, ((k, _), models) in enumerate(queries.items()):
                for model in models:
                    if first[j] is None:
                        survivors[model].add(k)
                    else:
                        failures[model][k] = {"counts": dict(counts[j]), "first": first[j]}
    reports = {}
    archive = json.loads((w.HERE / "held_out/report.json").read_text())["runs"]
    for name, good in survivors.items():
        old = archive[name]
        pairs = Counter(t["pair"] for t in tasks if t["id"] in good)
        reports[name] = {
            "original_pairs": old["answerable_pair_accuracy"]["correct"],
            "pairs": sum(v == 2 for v in pairs.values()),
            "original_single": old["answerable_single_accuracy"]["correct"],
            "single": len(good),
            "lost": failures[name],
        }
    return {
        "groups": len(groups),
        "histories_per_group": COUNT,
        "distinct_task_sql_executions": total,
        "batch_sha256": digest.hexdigest(),
        "models": reports,
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2, sort_keys=True, allow_nan=False) + "\n")
