"""Compare all frozen models on two ways of asking each handoff question."""

import json
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import chain
from pathlib import Path

from .....evaluate import execute, unwrap
from ...cell.field import grade
from ...witness.scope_score import read
from ..fixtures import historical
from .design import make, prompts, tiny
from .predict import models


def evaluate(tests, item):
    key, sql = item
    i = int(key.split("/")[0])
    counts = Counter()
    history = Counter()
    examples = {}
    for start in range(0, len(tests), 8):
        batch = tests[start : start + 8]
        answers = execute([p for p, _ in batch], sql)
        for (path, gold), answer in zip(batch, answers, strict=True):
            for kind in grade(answer, gold[i]):
                if not kind:
                    continue
                counts[kind] += 1
                if int(path.name) >= 4:
                    history[kind] += 1
                if kind not in ("correct", "same_rank"):
                    examples.setdefault(kind, {"fixture": path.name, "expected": gold[i], "actual": answer})
    return {"all": dict(counts), "history": dict(history), "examples": examples}


def summarize(details):
    good = {k for k, v in details.items() if v["all"].get("correct") == 64}
    stable = {i for i in range(8) if all(f"{i}/{s}" in good for s in (0, 1))}
    pairs = [i for i in range(4) if {2 * i, 2 * i + 1} <= stable]
    costs = sum((Counter(details[f"0/{s}"]["history"]) for s in (0, 1)), Counter())
    return {
        "pairs": pairs,
        "both_wordings": sorted(stable),
        "individual": len(good),
        "starting_cost": dict(costs),
        "details": details,
    }


def run(folder, metr):
    expected = prompts()
    if read(folder / "prompts.jsonl") != expected:
        raise ValueError("Changed handoff prompts")
    outputs = {}
    for name in models(Path(".")):
        rows = read(folder / (name + ".jsonl"))
        if [r["id"] for r in rows] != [p["id"] for p in expected]:
            raise ValueError(name)
        outputs[name] = {r["id"]: unwrap(r["output"]) for r in rows}
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        tests = []
        for i, groups in enumerate(chain(tiny(), historical(metr))):
            path = Path(tmp) / str(i)
            tests.append((path, make(path, groups)))
        if len(tests) != 64:
            raise ValueError("Incomplete histories")
        jobs = sorted({item for rows in outputs.values() for item in rows.items()})
        results = dict(zip(jobs, pool.map(lambda item: evaluate(tests, item), jobs), strict=True))
    return {name: summarize({k: results[k, v] for k, v in rows.items()}) for name, rows in outputs.items()}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1]), Path(sys.argv[2])), indent=2) + "\n")
