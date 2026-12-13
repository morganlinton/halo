"""Replay every prediction. Keep the fresh quiz separate from the two inspected diagnostics."""

import json
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ....evaluate import execute, unwrap
from ....generate import dump_rows
from ...grade import grade as development
from ..cell import field
from ..witness.scope_score import read
from . import data, fixtures


def load(folder, expected):
    ids = [r["id"] for r in expected]
    arms = {}
    stats = None
    for seed in (41, 42, 43):
        root = folder / str(seed)
        trained = json.loads((root / "training.json").read_text())
        if read(root / "prompts.jsonl") != expected or (stats is not None and trained != stats):
            raise ValueError("Prompt or training drift")
        stats = trained
        for arm in (["base", "selected"] if seed == 41 else []) + list(data.ARMS):
            rows = read(root / (arm + ".jsonl"))
            if [r["id"] for r in rows] != ids:
                raise ValueError((arm, seed))
            name = arm if arm in ("base", "selected") else f"{arm}-{seed}"
            arms[name] = {r["id"]: r["output"] for r in rows}
    return arms, stats


def subset(outputs, prefix):
    return [{"id": k.split("/", 1)[1], "output": v} for k, v in outputs.items() if k.startswith(prefix + "/")]


def evaluate(suites, item):
    key, sql = item
    _, layout, j, s = key.split("/")
    tests = suites[int(layout)]
    counts = Counter()
    first = {}
    for start in range(0, len(tests), 8):
        batch = tests[start : start + 8]
        answers = execute([p for p, _ in batch], sql)
        for (p, gold), answer in zip(batch, answers, strict=True):
            truth = gold[2 * int(j) + int(s)]
            outcome, rank = field.grade(answer, truth)
            for kind in (outcome, rank):
                if kind:
                    counts[kind] += 1
                    if kind not in ("correct", "same_rank"):
                        first.setdefault(kind, {"fixture": p.name, "expected": truth, "actual": answer})
    return {"counts": dict(counts), "examples": first}


def summarize(details):
    good = {k for k, v in details.items() if v["counts"].get("correct", 0) == 18}
    pairs = [f"new/{i}/{j}" for i in range(4) for j in range(8) if all(f"new/{i}/{j}/{s}" in good for s in range(2))]
    familiar = sum(int(k.split("/")[-1]) < 6 for k in pairs)
    counts = sum((Counter(v["counts"]) for v in details.values()), Counter())
    return {
        "pairs": len(pairs),
        "familiar": familiar,
        "novel": len(pairs) - familiar,
        "single": len(good),
        "solved": pairs,
        "totals": dict(counts),
    }


def verdict(scores, dev):
    diff = {
        other: [scores[f"contract-{s}"]["pairs"] - scores[f"{other}-{s}"]["pairs"] for s in (41, 42, 43)]
        for other in ("neutral", "direct")
    }
    return {
        "delta": diff,
        "promising": sum(v > 0 for v in diff["neutral"]) >= 2 and all(sum(v) > 0 for v in diff.values()),
        "development_regression": {
            a: sum(dev[f"{a}-{s}"] for s in (41, 42, 43)) < 3 * dev["selected"] for a in data.ARMS
        },
    }


def run(folder, metr):
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        root = Path(tmp)
        build = root / "build"
        data.build(build)
        arms, stats = load(folder, read(build / "prompts.jsonl"))
        suites = [fixtures.suite(root, layout, i, True) for i, layout in enumerate(data.QUIZ)]
        keys = sorted({(k, unwrap(v)) for rows in arms.values() for k, v in rows.items() if k.startswith("new/")})
        results = dict(zip(keys, pool.map(lambda item: evaluate(suites, item), keys), strict=True))
        details = {
            name: {k: results[k, unwrap(v)] for k, v in rows.items() if k.startswith("new/")}
            for name, rows in arms.items()
        }
        scores = {name: summarize(d) for name, d in details.items()}
        historical = root / "historical"
        historical.mkdir()
        dump_rows(historical / "prompts.jsonl", field.prompts())

        def old(name):
            path = root / (name + ".jsonl")
            dump_rows(path, subset(arms[name], "dev"))
            dump_rows(historical / path.name, subset(arms[name], "field"))
            return development(build / "dev", path)

        dev = dict(zip(arms, pool.map(old, arms), strict=True))
        pairs = {k: v["summary"]["answerable_pair_accuracy"]["correct"] for k, v in dev.items()}
        return {
            "training": stats,
            "verdict": verdict(scores, pairs),
            "fresh": scores,
            "dev_pairs": pairs,
            "field": field.run(metr, historical),
            "details": details,
            "dev": dev,
        }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1]), Path(sys.argv[2])), indent=2) + "\n")
