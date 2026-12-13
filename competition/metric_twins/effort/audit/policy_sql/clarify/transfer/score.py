"""Match three prompt attempts and one exact simulated reply for every Glimmer checkpoint."""

import json
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ......evaluate import unwrap
from ....witness.scope_score import read
from ...language import compile_query
from ...score import evaluate
from ..score import item, totals
from .design import LAYOUT, fixtures, ledger, prompts


def expand(sql):
    try:
        return compile_query(LAYOUT, unwrap(sql))
    except ValueError:
        return None


def verify(folder):
    policy = folder.parents[2]
    expected = {}
    for seed in ("41", "42", "43"):
        for arm, parent in [("projection", policy), ("variety", policy / "variety")]:
            hashes = json.loads((parent / "results" / seed / "weights.json").read_text())
            expected[arm + "-" + seed] = hashes[arm]
    if json.loads((folder / "weights.json").read_text()) != expected or read(folder / "prompts.jsonl") != prompts():
        raise ValueError("Weights or prompts changed")
    return ["base", *expected]


def aggregate(decisions, good, keys):
    def count(fn):
        return totals({k: fn(k, decisions[k]) for k in keys}, good)

    out = {k: count(lambda _, v, k=k: v[k]) for k in ("vote", "active")}
    for i in "012":
        out["single-" + i] = count(lambda _, v, i=i: i)
    out["available"] = count(lambda k, v: next((n for n in v["eligible"] if n in good[k]), None))
    draws = [count(lambda _, v, i=i: v["random"][i]) for i in range(64)]
    out["random_mean"] = {k: sum(d[k] for d in draws) / 64 for k in draws[0]}
    out["lost_correct"] = sum(decisions[k]["vote"] in good[k] and decisions[k]["active"] not in good[k] for k in keys)
    return out


def run(folder):
    names = verify(folder)
    expected = [p["id"] for p in prompts()]
    texts = {
        p["id"]: p["messages"][0]["content"].split("Now answer this request. ")[1]
        for p in prompts()
        if p["id"].startswith("transfer/0/")
    }
    outputs = {}
    for name in names:
        rows = read(folder / (name + ".jsonl"))
        if [r["id"] for r in rows] != expected:
            raise ValueError(name)
        outputs[name] = {r["id"]: r["output"] for r in rows}
    tasks = {
        (name, k): {i: rows[k.replace("transfer/0/", f"transfer/{i}/")] for i in "012"}
        for name, rows in outputs.items()
        for k in texts
    }
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        # Lock all choices before executing any candidate on the scoring histories.
        def select(pair):
            return item(pair[1], texts[pair[1]], tasks[pair], ledger)

        decisions = dict(zip(tasks, pool.map(select, tasks), strict=True))
        cases = {("transfer", 0): fixtures(Path(tmp))}
        jobs = list(dict.fromkeys((k, expand(v)) for (_, k), answers in tasks.items() for v in answers.values()))
        grades = dict(zip(jobs, pool.map(lambda job: evaluate(cases, job), jobs), strict=True))
    result = {}
    for name in names:
        checks = {k: decisions[name, k] for k in texts}
        outcomes = {k: {i: grades[k, expand(v)] for i, v in tasks[name, k].items()} for k in texts}
        good = {k: {i for i, v in answers.items() if v["passed"]} for k, answers in outcomes.items()}
        fresh = [k for k in texts if int(k.split("/")[3]) >= 4]
        result[name] = {
            "all": aggregate(checks, good, list(texts)),
            "primary": aggregate(checks, good, fresh),
            "choices": checks,
            "outcomes": outcomes,
        }
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2, allow_nan=False) + "\n")
