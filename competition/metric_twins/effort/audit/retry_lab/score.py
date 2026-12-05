"""Separate numerical accuracy, decision quality, coverage and previously inspected checks."""

import json
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean

from ....evaluate import execute, unwrap
from ....generate import dump_rows
from ...grade import grade as development
from ...rehearse import science_score
from ..cell.field import grade
from ..contracts import score as old
from ..witness.scope_score import read
from . import check as dashboard
from . import data, fixtures

BUDGET = 250000


def decision(gain, cost, budget=BUDGET):
    if gain is None or cost is None or not 0 <= gain <= 1 or not 0 <= cost < float("inf"):
        return None
    return budget * gain > cost


def decisions(records):
    regrets = []
    wrong = 0
    always = []
    never = []
    for row in records:
        gain, cost = row["truth"]
        net = BUDGET * gain - cost
        choice = decision(*row["prediction"])
        if choice is None:
            continue
        miss = choice != (net > 0)
        wrong += miss
        regrets.append(abs(net) if miss else 0)
        always.append(max(0, -net))
        never.append(max(0, net))
    return {
        "total": len(records),
        "usable": len(regrets),
        "wrong": wrong,
        "mean_regret": mean(regrets) if regrets else None,
        "always_regret": mean(always) if always else None,
        "never_regret": mean(never) if never else None,
    }


def evaluate(suites, item):
    key, sql = item
    prefix, layout, j, s = key.split("/")
    i = 2 * int(j) + int(s)
    tests = suites[prefix, layout]
    counts = Counter()
    first = {}
    decisions_by_agent = {}
    for start in range(0, len(tests), 8):
        batch = tests[start : start + 8]
        answers = execute([p for p, _ in batch], sql)
        for (path, gold), answer in zip(batch, answers, strict=True):
            truth = gold[i]
            outcome, rank = grade(answer, truth)
            for kind in (outcome, rank):
                if kind:
                    counts[kind] += 1
                    if kind not in ("correct", "same_rank"):
                        first.setdefault(kind, {"fixture": path.name, "expected": truth, "actual": answer})
            if prefix == "history" and i in (4, 6):
                got = dict(answer["rows"]) if rank else {}
                for agent, value in zip("AB", truth, strict=True):
                    decisions_by_agent[path.name + "/" + agent] = (value, got.get(agent))
    return {"counts": dict(counts), "examples": first}, decisions_by_agent


def summary(details, n):
    good = {k for k, v in details.items() if v["counts"].get("correct", 0) == n}
    pairs = sorted(k[:-2] for k in good if k.endswith("/0") and k[:-1] + "1" in good)
    familiar = sum(int(k.split("/")[-1]) < 4 for k in pairs)
    return {
        "pairs": len(pairs),
        "familiar": familiar,
        "novel": len(pairs) - familiar,
        "single": len(good),
        "solved": pairs,
        "totals": dict(sum((Counter(v["counts"]) for v in details.values()), Counter())),
    }


def load(folder, expected):
    arms = {}
    stats = None
    for seed in (41, 42, 43):
        root = folder / str(seed)
        training = json.loads((root / "training.json").read_text())
        if read(root / "sql-prompts.jsonl") != expected or (stats is not None and training != stats):
            raise ValueError("Changed prompts or lessons")
        stats = training
        names = ["base", "selected", "direct-41", "neutral-41", "contract-41"] if seed == 41 else []
        for arm in names + list(data.ARMS):
            rows = read(root / (arm + ".jsonl"))
            if [r["id"] for r in rows] != [r["id"] for r in expected] + list(answers()):
                raise ValueError((seed, arm))
            arms[arm if arm in names else f"{arm}-{seed}"] = {r["id"]: r["output"] for r in rows}
    return arms, stats


def answers():
    return json.loads((Path(__file__).parents[2] / "rehearsal/probe.json").read_text())["answers"]


def build_suites(root, metr):
    suites = {
        ("retry", str(i)): fixtures.suite(root, layout, i, fixtures.synthetic(48293 + i))
        for i, layout in enumerate(data.TEST)
    }
    suites["history", "2"] = fixtures.suite(root, data.TEST[2], "historical", fixtures.historical(metr))
    return suites


def keys(rows):
    items = {k: unwrap(v) for k, v in rows.items() if k.startswith(("retry/", "new/"))}
    items.update(
        {
            k.replace("retry/", "history/"): v
            for k, v in items.items()
            if k.startswith("retry/2/") and int(k.split("/")[2]) < 4
        }
    )
    return items


def policy_report(items, results):
    details = {k: results[k, sql][0] for k, sql in items.items()}
    gain, cost = [results[k, items[k]][1] for k in ("history/2/3/0", "history/2/2/0")]
    records = [{"id": k, "truth": [gain[k][0], cost[k][0]], "prediction": [gain[k][1], cost[k][1]]} for k in gain]
    if len(records) != 120:
        raise ValueError("Missing decisions")

    def part(prefix):
        return {k: v for k, v in details.items() if k.startswith(prefix + "/")}

    return {
        "retry": summary(part("retry"), 19),
        "historical": summary(part("history"), 60),
        "decision": decisions(records),
        "checker": dashboard.verify(data.TEST[2], items["history/2/3/0"], items["history/2/2/0"]),
        "records": records,
        "details": details,
    }


def run(folder, metr):
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        root = Path(tmp)
        data.build(root / "build", [])
        arms, stats = load(folder, read(root / "build/prompts.jsonl"))
        suites = build_suites(root, metr)
        oldroot = root / "previous"
        oldroot.mkdir()
        previous = [old.fixtures.suite(oldroot, layout, i, True) for i, layout in enumerate(old.data.QUIZ)]

        queries = {name: keys(rows) for name, rows in arms.items()}
        jobs = sorted({item for items in queries.values() for item in items.items()})

        def check(item):
            return (old.evaluate(previous, item), {}) if item[0].startswith("new/") else evaluate(suites, item)

        results = dict(zip(jobs, pool.map(check, jobs), strict=True))

        def report(name):
            rows = arms[name]
            items = queries[name]
            policy = policy_report(items, results)
            path = root / (name + ".jsonl")
            dump_rows(path, old.subset(rows, "dev"))
            dev = development(root / "build/mix/dev", path)
            return {
                **policy,
                "aggregate": old.summarize({k: v for k, v in policy["details"].items() if k.startswith("new/")}),
                "dev_pairs": dev["summary"]["answerable_pair_accuracy"]["correct"],
                "arc": science_score(answers(), {k: rows[k] for k in answers()}),
                "dev": dev,
            }

        reports = dict(zip(arms, pool.map(report, arms), strict=True))
    delta = [reports[f"staged-{s}"]["retry"]["pairs"] - reports[f"nested-{s}"]["retry"]["pairs"] for s in (41, 42, 43)]
    return {
        "training": stats,
        "delta": delta,
        "signal": sum(x > 0 for x in delta) >= 2 and sum(delta) > 0,
        "models": reports,
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1]), Path(sys.argv[2])), indent=2) + "\n")
