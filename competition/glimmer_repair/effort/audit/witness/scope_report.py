"""Replay the event-scope pilot, including every loss on the other nine pairs."""

import json
import sys
import tempfile
from pathlib import Path

from ....evaluate import unwrap
from . import prospect, scope_practice, scope_score
from .scope_run import ARMS
from .transfer import compare


def contrast(old, new):
    before = set(old["other_solved"])
    after = set(new["other_solved"])
    return {
        "scope_delta": new["scope"]["pairs"] - old["scope"]["pairs"],
        "alignment": new["alignment"],
        "gained": sorted(after - before),
        "lost": sorted(before - after),
        "meets_rule": new["scope"]["pairs"] > old["scope"]["pairs"] and new["alignment"] and len(after) >= len(before),
    }


def run(folder):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        scope_practice.build(root / "quiz", True)
        read = scope_score.read
        tasks = read(root / "quiz/tasks.jsonl")
        expected = read(root / "quiz/prompts.jsonl") + prospect.prompts()
        if read(folder / "prompts.jsonl") != expected:
            raise ValueError("Changed prompts")
        gold = {}
        paths = []
        for i, (rows, labels) in enumerate(prospect.truth_inputs()):
            path = root / str(i)
            paths.append(path)
            gold[str(i)] = prospect.fixture(path, rows, labels)
        cache = {}
        arms = {}
        for arm in ARMS:
            predictions = read(folder / (arm + ".jsonl"))
            if [r["id"] for r in predictions] != [r["id"] for r in expected]:
                raise ValueError(arm)
            scope = scope_score.score(tasks, predictions[: len(tasks)])
            status = {}
            for row in predictions[len(tasks) :]:
                key = row["id"], unwrap(row["output"])
                if key not in cache:
                    results = compare(paths, gold, *key)
                    cache[key] = next(([k, *v] for k, v in results.items() if v[0] != "pass"), None)
                status[row["id"]] = cache[key]
            solved = {k: all(status[f"{k}-{j}"] is None for j in (0, 1)) for k in prospect.QUESTIONS}
            arms[arm] = {
                "scope": scope,
                "alignment": solved.pop("alignment"),
                "other_solved": [k for k, v in solved.items() if v],
                "first_failure": status,
            }
        comparisons = {}
        for method in ("vanilla", "paired"):
            changes = [contrast(arms[f"old-{method}-{seed}"], arms[f"new-{method}-{seed}"]) for seed in (41, 42)]
            comparisons[method] = {"seeds_41_42": changes, "promising": all(x["meets_rule"] for x in changes)}
        return {"comparisons": comparisons, "arms": arms}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2) + "\n")
