"""Score fresh answers against independent references and fixed three-log suites."""

import json
import sys
import tempfile
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean

from ....evaluate import equivalent, execute, unwrap
from .measure import designs, validate
from .prospect import ARMS, HERE, QUESTIONS, fixture, prompts, truth_inputs

FIXED = ("deepseek", "repair", "empty-groups")


def inputs():
    for i, data in enumerate(truth_inputs()):
        yield f"reference-{i}", data
    small = dict(designs(HERE / "designs"))
    small["deepseek"] = small.pop("designer/deepseek-flash")
    del small["designer/glm-5.4"]
    for name in FIXED[1:]:
        small[name] = json.loads((HERE / (name + ".json")).read_text())
    for name, data in small.items():
        yield name, (validate(data), [("A", "bug"), ("A", "urgent"), ("B", "feature")])


def read(folder):
    expected = prompts()

    def load(name):
        return [json.loads(line) for line in (folder / (name + ".jsonl")).read_text().splitlines()]

    if load("prompts") != expected:
        raise ValueError("Prompt drift")
    copies = defaultdict(list)
    for arm in ARMS:
        rows = load(arm)
        if [r["id"] for r in rows] != [r["id"] for r in expected]:
            raise ValueError(f"Missing, reordered or duplicate answers for {arm}")
        for row in rows:
            copies[row["id"], unwrap(row["output"])].append(arm)
    return copies


def controls(hits, group, score):
    sets = [v for k, v in hits.items() if k.startswith(group + "/")]
    if len(sets) != 32:
        raise ValueError(group)
    counts = [len(a | b | c) for a, b, c in combinations(sets, 3)]
    return {
        "triples": len(counts),
        "mean": mean(counts),
        "min": min(counts),
        "max": max(counts),
        "below_fixed": sum(n < score for n in counts),
        "tied": counts.count(score),
    }


def compare(paths, gold, key, sql):
    results = []
    for i in range(0, len(paths), 8):
        results.extend(execute(paths[i : i + 8], sql))
    return {
        name: (
            "error" if "error" in answer else "pass" if equivalent(answer, expected[key], False) else "wrong",
            answer,
            expected[key],
        )
        for (name, expected), answer in zip(gold.items(), results, strict=True)
    }


def run(folder):
    copies = read(folder)
    catalog = []
    by_arm = {arm: {} for arm in ARMS}
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        gold = {}
        for name, (rows, labels) in inputs():
            path = Path(tmp) / str(len(paths))
            paths.append(path)
            gold[name] = fixture(path, rows, labels)
        hits = {k: set() for k in gold if not k.startswith("reference-")}
        failures = Counter()
        contradictions = Counter()
        for i, ((key, sql), arms) in enumerate(sorted(copies.items())):
            results = compare(paths, gold, key, sql)
            refs = [v[0] for k, v in results.items() if k.startswith("reference-")]
            status = "invalid" if "error" in refs else "wrong" if "wrong" in refs else "pass"
            for arm in arms:
                by_arm[arm][key] = status
            item = {
                "id": i,
                "question": key,
                "sql": sql,
                "arms": arms,
                "reference": status,
                "first_reference_failure": next(
                    ([k, *v] for k, v in results.items() if k.startswith("reference-") and v[0] != "pass"), None
                ),
                "fixed": {k: results[k] for k in FIXED},
            }
            catalog.append(item)
            if status == "invalid":
                continue
            for k, bucket in hits.items():
                outcome = results[k][0]
                if outcome == "error":
                    failures[k] += 1
                if outcome == "wrong":
                    if status == "wrong":
                        bucket.add(i)
                    else:
                        contradictions[k] += 1
    caught = set.union(*(hits[k] for k in FIXED))
    wrong = {r["id"] for r in catalog if r["reference"] == "wrong"}
    arms = {
        arm: {
            **Counter(rows.values()),
            "pairs": sum(all(rows[f"{k}-{j}"] == "pass" for j in (0, 1)) for k in QUESTIONS),
        }
        for arm, rows in by_arm.items()
    }
    return {
        "arms": arms,
        "distinct": Counter(r["reference"] for r in catalog),
        "caught": len(caught),
        "missed": sorted(wrong - caught),
        "fixed_contradictions": [
            r["id"] for r in catalog if r["reference"] == "pass" and any(v[0] == "wrong" for v in r["fixed"].values())
        ],
        "execution_failures": failures,
        "contradictions": contradictions,
        "controls": {k: controls(hits, k, len(caught)) for k in ("random", "search")},
        "hits": {k: sorted(v) for k, v in hits.items()},
        "catalog": catalog,
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2) + "\n")
