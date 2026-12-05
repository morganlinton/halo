"""Grade matched snapshots and count silent numerical failures separately from unusable outputs."""

import json
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ....evaluate import execute, unwrap
from ....generate import dump_rows
from ...grade import grade as development
from ...rehearse import science_score
from ..cell import field
from ..contracts.score import subset
from ..retry_lab.score import answers
from ..witness.scope_score import read
from . import data, design


def load(folder, expected):
    arms = {}
    stats = None
    for seed in (41, 42, 43):
        root = folder / str(seed)
        trained = json.loads((root / "training.json").read_text())
        if read(root / "sql-prompts.jsonl") != expected or (stats is not None and trained != stats):
            raise ValueError("Changed prompts or lessons")
        stats = trained
        names = (["base", "selected"] if seed == 41 else []) + [f"direct-{seed}"]
        for arm in names + list(data.ARMS):
            rows = read(root / (arm + ".jsonl"))
            if [r["id"] for r in rows] != [r["id"] for r in expected] + list(answers()):
                raise ValueError((seed, arm))
            arms[arm if arm in names else f"{arm}-{seed}"] = {r["id"]: r["output"] for r in rows}
    return arms, stats


def evaluate(suites, item):
    key, sql = item
    _, which, layout, j, s = key.split("/")
    tests = suites[int(which), int(layout)]
    counts = Counter()
    first = {}
    previous = None
    for start in range(0, len(tests), 8):
        batch = tests[start : start + 8]
        results = execute([p for p, _ in batch], sql)
        for (path, gold), answer in zip(batch, results, strict=True):
            truth = gold[2 * int(j) + int(s)]
            outcome, rank = field.grade(answer, truth)
            counts[outcome] += 1
            if rank:
                counts[rank] += 1
            detail = {"fixture": path.name, "expected": truth, "actual": answer}
            if outcome != "correct":
                first.setdefault(outcome, detail)
            if int(layout) >= 2:
                if path.name.endswith("-0"):
                    previous = (outcome, detail)
                else:
                    if previous is None or previous[1]["expected"] != truth:
                        raise ValueError("Unmatched histories")
                    if previous[0] == "correct":
                        counts["initial_correct"] += 1
                        if outcome == "wrong_number":
                            counts["silent_switch"] += 1
                            first.setdefault("silent_switch", {"before": previous[1], "after": detail})
                    previous = None
    if previous is not None:
        raise ValueError("Missing changed snapshot")
    return {"passed": counts["correct"] == len(tests), "counts": dict(counts), "examples": first}


def summarize(details):
    good = {k for k, v in details.items() if v["passed"]}
    solved = []
    layouts = [0] * 4
    for which in range(2):
        for j in range(8):
            flags = [all(f"bind/{which}/{layout}/{j}/{s}" in good for s in range(2)) for layout in range(4)]
            for i, ok in enumerate(flags):
                layouts[i] += ok
            if all(flags):
                solved.append(f"{which}/{j}")
    total = sum((Counter(v["counts"]) for v in details.values()), Counter())
    return {
        "robust": len(solved),
        "solved": solved,
        "layouts": layouts,
        "single": len(good),
        "affected": sum("silent_switch" in v["examples"] for v in details.values()),
        "totals": dict(total),
    }


def run(folder, metr):
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        root = Path(tmp)
        data.build(root / "build", [])
        arms, stats = load(folder, read(root / "build/prompts.jsonl"))
        suites = {(w, i): design.suite(root, w, i) for w in range(2) for i in range(4)}
        queries = {n: {k: unwrap(v) for k, v in rows.items() if k.startswith("bind/")} for n, rows in arms.items()}
        jobs = sorted({item for q in queries.values() for item in q.items()})
        results = dict(zip(jobs, pool.map(lambda item: evaluate(suites, item), jobs), strict=True))
        historical = root / "historical"
        historical.mkdir()
        dump_rows(historical / "prompts.jsonl", field.prompts())

        def one(name):
            rows = arms[name]
            details = {k: results[k, v] for k, v in queries[name].items()}
            path = root / (name + ".jsonl")
            dump_rows(path, subset(rows, "dev"))
            dump_rows(historical / path.name, subset(rows, "field"))
            dev = development(root / "build/prior/dev", path)
            return {
                "summary": summarize(details),
                "dev_pairs": dev["summary"]["answerable_pair_accuracy"]["correct"],
                "arc": science_score(answers(), {k: rows[k] for k in answers()}),
                "details": details,
                "dev": dev,
            }

        models = dict(zip(arms, pool.map(one, arms), strict=True))
        history = field.run(metr, historical)
    delta = {
        a: [models[f"{a}-{s}"]["summary"]["robust"] - models[f"direct-{s}"]["summary"]["robust"] for s in (41, 42, 43)]
        for a in data.ARMS
    }
    return {
        "training": stats,
        "delta": delta,
        "signal": sum(x > 0 for x in delta["varied"]) >= 2 and sum(delta["varied"]) > 0,
        "models": models,
        "field": history,
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1]), Path(sys.argv[2])), indent=2) + "\n")
