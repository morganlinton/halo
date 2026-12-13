"""Simulate one exact reply. Select from saved queries before consulting their test outcomes."""

import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean

from ...witness.scope_score import read
from ..crossover import design as swap
from ..variety import data, design
from .probe import choose, retain, signatures, winner

ROOT = Path(__file__).resolve().parents[1]


def load(study):
    folder = ROOT / study / "results"
    report = json.loads((folder / "report.json").read_text())
    if study == "crossover":
        prompts = swap.prompts()
        prefix = "projection/"
        oracle = swap.ledger
        names = list(report)

        def source(n):
            return folder / (n + ".jsonl")
    else:
        prompts = data.prompts()
        prefix = "fresh/"
        oracle = design.ledger
        names = [n for n in report if n != "selected"]

        def source(n):
            seed = "41" if n == "base" else n.split("-")[1]
            return folder / seed / (("variety" if n.startswith("variety-") else n) + ".jsonl")

    texts = {
        p["id"]: p["messages"][0]["content"].split("Now answer this request. ")[1]
        for p in prompts
        if p["id"].startswith(prefix)
    }
    candidates = {n: {r["id"]: r["output"] for r in read(source(n))} for n in names}
    return texts, candidates, oracle, report


def decide(votes, sql, reply, index):
    kept = votes if index is None else retain(votes, index, reply(index))
    return winner(kept, sql)


def item(key, question, sql, oracle):
    cases, votes = signatures(question, sql)
    _, _, mode, j, _ = key.split("/")

    def reply(i):
        return int(oracle(cases[i][0], cases[i][1 + int(mode)])[int(j)])

    active = choose(votes)
    rng = random.Random("check-v1/" + key)
    random_ids = [rng.randrange(len(cases)) for _ in range(64)]
    result = {
        "eligible": list(votes),
        "vote": winner(votes, sql),
        "active": decide(votes, sql, reply, active),
        "random": [decide(votes, sql, reply, i) for i in random_ids],
        "individual": {k: decide({k: v}, sql, reply, active) for k, v in votes.items()},
    }
    if active is not None:
        result["example"] = {
            "attempts": cases[active],
            "reply": reply(active),
            "suggestions": {k: v[active] for k, v in votes.items()},
        }
    return result


def totals(picks, correct):
    good = {k for k, v in picks.items() if v in correct[k]}
    groups = {}
    for key in picks:
        _, _, m, j, _ = key.split("/")
        groups.setdefault((m, int(j) // 2), []).append(key in good)
    if any(len(v) != 4 for v in groups.values()):
        raise ValueError("Incomplete group")
    answered = sum(v is not None for v in picks.values())
    return {
        "correct": len(good),
        "wrong": answered - len(good),
        "declined": len(picks) - answered,
        "pairs": sum(all(v) for v in groups.values()),
    }


def run(study):
    texts, candidates, oracle, report = load(study)

    def solve(k):
        return item(k, texts[k], {n: rows[k] for n, rows in candidates.items()}, oracle)

    with ThreadPoolExecutor(max_workers=4) as pool:
        details = dict(zip(texts, pool.map(solve, texts), strict=True))
    correct = {k: {n for n in candidates if report[n]["details"][k]["passed"]} for k in texts}

    def score(select):
        return totals({k: select(k, v) for k, v in details.items()}, correct)

    results = {method: score(lambda k, v, method=method: v[method]) for method in ("vote", "active")}
    results["available"] = score(lambda k, v: next((n for n in v["eligible"] if n in correct[k]), None))
    draws = [score(lambda k, v, i=i: v["random"][i]) for i in range(64)]
    results["random_mean"] = {k: mean(d[k] for d in draws) for k in draws[0]}
    results["individual_after_check"] = {n: score(lambda k, v, n=n: v["individual"].get(n)) for n in candidates}
    return {"summary": results, "random_runs": draws, "details": details}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(sys.argv[1]), indent=2, allow_nan=False) + "\n")
