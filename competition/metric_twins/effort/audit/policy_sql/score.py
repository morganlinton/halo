"""Measure training within each interface and keep the historical replay separate."""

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
from ..cell.field import grade
from ..contracts.score import subset
from ..retry_lab.fixtures import historical
from ..retry_lab.score import answers
from ..witness.scope_score import read
from . import data, design, fixtures
from .language import compile_query


def load(folder, build):
    outputs = {}
    stats = None
    for seed in (41, 42, 43):
        root = folder / str(seed)
        trained = json.loads((root / "training.json").read_text())
        if stats is not None and trained != stats:
            raise ValueError("Changed lessons")
        stats = trained
        for arm in design.ARMS:
            prompts = read(build / (arm + "-prompts.jsonl"))
            if read(root / (arm + "-sql.jsonl")) != prompts:
                raise ValueError("Changed prompts")
            for file in (["base-" + arm] if seed == 41 else []) + [arm]:
                rows = read(root / (file + ".jsonl"))
                if [r["id"] for r in rows] != [r["id"] for r in prompts] + list(answers()):
                    raise ValueError((seed, file))
                outputs[file if file != arm else f"{arm}-{seed}"] = {r["id"]: r["output"] for r in rows}
    return outputs, stats


def convert(name, key, output):
    sql = unwrap(output)
    if "projection" in name:
        try:
            return compile_query(design.TEST[int(key.split("/")[1])], sql)
        except ValueError:
            return None
    return sql


def evaluate(suites, item):
    key, sql = item
    prefix, i, m, j, _ = key.split("/")
    tests = suites[prefix, int(i)]
    if sql is None:
        return {"passed": False, "counts": {"invalid_projection": len(tests)}, "examples": {}}
    counts = Counter()
    first = {}
    for start in range(0, len(tests), 8):
        batch = tests[start : start + 8]
        results = execute([p for p, _ in batch], sql)
        for (path, gold), actual in zip(batch, results, strict=True):
            truth = gold[design.MODES[int(m)]][int(j)]
            for reason in grade(actual, truth):
                if not reason:
                    continue
                counts[reason] += 1
                if reason not in ("correct", "same_rank"):
                    first.setdefault(reason, {"fixture": path.name, "expected": truth, "actual": actual})
    return {"passed": counts["correct"] == len(tests), "counts": dict(counts), "examples": first}


def summary(details, prefix):
    selected = {k: v for k, v in details.items() if k.startswith(prefix + "/")}
    good = {k for k, v in selected.items() if v["passed"]}
    layouts = range(2 if prefix == "policy" else 1)
    solved = []
    strict = []
    for j in range(8):
        flags = []
        for i in layouts:
            for m in range(2):
                ok = all(f"{prefix}/{i}/{m}/{2 * j + s}/{w}" in good for s in (0, 1) for w in (0, 1))
                flags.append(ok)
                if ok:
                    solved.append([i, m, j])
        if all(flags):
            strict.append(j)
    return {
        "pairs": len(solved),
        "solved": solved,
        "strict": strict,
        "single": len(good),
        "familiar": sum(j < 4 for _, _, j in solved),
        "totals": dict(sum((Counter(v["counts"]) for v in selected.values()), Counter())),
    }


def build_suites(root, metr):
    suites = {
        ("policy", i): fixtures.suite(root, layout, i, fixtures.synthetic(59771))
        for i, layout in enumerate(design.TEST)
    }
    suites["history", 0] = fixtures.suite(root, design.TEST[0], "h", historical(metr))
    return suites


def score_queries(outputs, suites, pool):
    queries = {}
    for name, rows in outputs.items():
        items = {k: convert(name, k, v) for k, v in rows.items() if k.startswith("policy/")}
        items.update({k.replace("policy/", "history/"): v for k, v in items.items() if k.startswith("policy/0/")})
        queries[name] = items
    jobs = list(dict.fromkeys(item for rows in queries.values() for item in rows.items()))
    results = dict(zip(jobs, pool.map(lambda item: evaluate(suites, item), jobs), strict=True))
    reports = {}
    for name, items in queries.items():
        details = {k: results[k, v] for k, v in items.items()}
        reports[name] = {
            "fresh": summary(details, "policy"),
            "historical": summary(details, "history"),
            "details": details,
        }
    return reports


def run(folder, metr):
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        root = Path(tmp)
        data.build(root / "build", [])
        outputs, stats = load(folder, root / "build")
        reports = score_queries(outputs, build_suites(root, metr), pool)

        def other(name):
            rows = outputs[name]
            path = root / (name + ".jsonl")
            dump_rows(path, subset(rows, "dev"))
            dev = development(root / "build/prior/dev", path)
            reports[name].update(
                dev=dev,
                dev_pairs=dev["summary"]["answerable_pair_accuracy"]["correct"],
                arc=science_score(answers(), {k: rows[k] for k in answers()}),
            )

        list(pool.map(other, outputs))
    points = {k: v["fresh"]["pairs"] for k, v in reports.items()}
    gains = {a: [points[f"{a}-{s}"] - points["base-" + a] for s in (41, 42, 43)] for a in design.ARMS}
    vs_raw = [points[f"projection-{s}"] - points[f"raw-{s}"] for s in (41, 42, 43)]

    def signal(v):
        return sum(x > 0 for x in v) >= 2 and sum(v) > 0

    return {
        "training": stats,
        "gains": gains,
        "vs_raw": vs_raw,
        "projection_gain": signal(gains["projection"]),
        "beats_raw": signal(vs_raw),
        "models": reports,
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1]), Path(sys.argv[2])), indent=2) + "\n")
