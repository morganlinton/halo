"""Change the logs underneath fixed SQL. No additional model inference."""

import argparse
import json
import random
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from ...evaluate import equivalent, execute, reference, unwrap
from ..grade import load, rows
from ..reserved import prepare
from ..workflows import TOPICS, oracle, write_db
from .decision import classify
from .report import HELD


def simulate(repo, index):
    rng = random.Random(f"routing-stress-v1/{repo}/{index}")
    records = []
    for project in (repo, repo + "-archive"):
        size = rng.choice([3, 6, 10, 15])
        for model in ("Finch", "Heron"):
            for effort in ("low", "high"):
                success = rng.choice([0.1, 0.3, 0.6, 0.9])
                review = rng.choice([0.2, 0.5, 0.95])
                price = rng.choice([5, 10, 40, 80])
                for issue in range(size):
                    for attempt in range(1, 4):
                        passed = rng.random() < success
                        accepted = passed and rng.random() < review
                        records.append(
                            (
                                project,
                                model,
                                effort,
                                f"t-{issue}",
                                attempt,
                                int(passed),
                                int(accepted),
                                price + rng.randrange(4),
                            )
                        )
                        if passed:
                            break
    rng.shuffle(records)
    return records


def run(extra):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        prepare(root / "original")
        tasks = rows(root / "original/test.jsonl")
        paths = [HELD / (n + ".jsonl") for n in ["base", *json.loads((HELD / "weights.json").read_text())]]
        if extra:
            paths.extend(
                extra / (n + ".jsonl")
                for n in (
                    "original-worked-base",
                    "original-worked-vanilla-41",
                    "original-worked-paired-41",
                    "repeat-fresh-answers",
                )
            )
        models = {p.stem: load(root / "original", p, "test")[1] for p in paths}
        counts = {m: Counter() for m in models}
        decisions = {m: Counter() for m in models}
        solved = {m: defaultdict(list) for m in models}
        groups = defaultdict(list)
        for t in tasks:
            groups[t["group"]].append(t)
        for group, items in groups.items():
            repo = items[0]["contract"]["repository"]
            fixtures = []
            for i in range(32):
                path = root / f"{group}-{i}.sqlite"
                records = simulate(repo, i)
                write_db(path, items[0]["schema_family"], records)
                fixtures.append((path, records))
            for t in items:
                gold = []
                for path, records in fixtures:
                    expected = reference(path, t["sql"])
                    if sorted(expected["rows"]) != oracle(records, repo, TOPICS.index(t["topic"]), int(t["id"][-1])):
                        raise ValueError(f"Oracle mismatch on {path} for {t['id']}")
                    gold.append(expected)
                for name, predictions in models.items():
                    sql = unwrap(predictions[t["id"]])
                    results = []
                    for i in range(0, 32, 8):
                        results.extend(execute([p for p, _ in fixtures[i : i + 8]], sql))
                    flags = []
                    for result, target in zip(results, gold, strict=True):
                        correct = "rows" in result and equivalent(result, target, False)
                        flags.append(correct)
                        counts[name]["correct" if correct else result.get("error", "wrong_result")] += 1
                        decisions[name][classify(target["rows"], result, t["topic"] == "cost")] += 1
                    solved[name][t["pair"]].append(all(flags))
        return {
            name: {
                "pairs_all_32": [p for p, v in solved[name].items() if all(v)],
                "tables": counts[name],
                "winners": decisions[name],
            }
            for name in models
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extra", type=Path)
    sys.stdout.write(json.dumps(run(parser.parse_args().extra), indent=2) + "\n")
