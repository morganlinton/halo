"""Replay fixed SQL on small logs. No model inference."""

import json
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .....evaluate import equivalent, execute, grade, reference, unwrap
from ..run import MODELS, w
from ..run import grade as archive
from .design import FOUR, SIX, history, patterns

HERE = Path(__file__).resolve().parents[2]
SIZES = (4, 6, 10)


def sources():
    for style in ("plain", "worked"):
        for name in [*MODELS, *(f"shuffled-{s}" for s in (41, 42, 43))]:
            if name.startswith("shuffled"):
                path = HERE / "control" / ("original-" + ("worked-" if style == "worked" else "") + name + ".jsonl")
            elif style == "plain":
                path = w.HERE / "held_out" / (name + ".jsonl")
            else:
                parent = "results" if name == "base" or name.endswith("41") else "repeat"
                path = HERE / parent / ("original-worked-" + name + ".jsonl")
            yield style + "/" + name, path


def cases():
    for n in SIZES:
        for i, v in enumerate(patterns(min(n, 6))):
            yield f"{n}/{i}", v, n == 10, v == (FOUR if n == 4 else SIX)


def build(root, group, tasks):
    repo = "zephyr-" + str(int(group.split("-")[-1]) + 1)
    layout = tasks[0]["schema_family"]
    paths = []
    expected = defaultdict(list)
    for label, v, extra, _ in cases():
        p = root / (group + "-" + label.replace("/", "-"))
        rows = history(repo, v, extra)
        w.write_db(p, layout, rows)
        paths.append(p)
        for task in tasks:
            key = task["id"]
            gold = {"columns": 3, "rows": w.oracle(rows, repo, w.TOPICS.index(task["topic"]), int(key[-1]))}
            if not equivalent(reference(p, task["sql"]), gold, False):
                raise ValueError((key, label))
            expected[key].append(gold)
    return paths, expected


def summarize(rows, labels):
    valid = [r for r in rows if r["original"] in ("correct", "wrong_result")]
    wrong = sum(r["original"] == "wrong_result" for r in valid)
    counts = []
    for i in range(len(labels) + 1):
        hits = loss = errors = 0
        for r in valid:
            fail = r["checks"][i]
            errors += fail == "e"
            if r["original"] == "correct":
                loss += fail != "."
            else:
                hits += fail != "."
        counts.append({"caught": hits, "missed": wrong - hits, "challenged": loss, "errors": errors})
    out = {"requests": len(rows), "excluded": len(rows) - len(valid), "wrong": wrong, "simple": counts[0]}
    for n in SIZES:
        selected = [
            (c, b) for c, (label, _, _, b) in zip(counts[1:], labels, strict=True) if label.startswith(str(n) + "/")
        ]
        (chosen,) = [c for c, b in selected if b]
        out[str(n)] = {
            "chosen": chosen,
            "patterns": len(selected),
            "mean": {k: sum(c[k] for c, _ in selected) / len(selected) for k in chosen},
            "best_caught": max(c["caught"] for c, _ in selected),
        }
    return out


def run(root):
    w.generate(root, "test")
    jobs = defaultdict(list)
    tasks = {}
    for name, path in sources():
        items, answers = archive.load(root, path, "test")
        for t in items:
            k = t["id"]
            tasks[k] = t
            jobs[k, unwrap(answers[k])].append(name)
    labels = list(cases())
    rows = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        for group in sorted({t["group"] for t in tasks.values()}):
            paths, gold = build(root, group, [t for t in tasks.values() if t["group"] == group])

            def check(job, paths=paths, gold=gold):
                key, sql = job
                status, _, valid, failed = grade(root, tasks[key], sql)
                checks = ""
                if valid:
                    checks = "x" if "simple" in failed else "."
                    actual = []
                    for start in range(0, len(paths), 8):
                        actual.extend(execute(paths[start : start + 8], sql))
                    checks += "".join(
                        "e" if "error" in a else "." if equivalent(a, b, False) else "x"
                        for a, b in zip(actual, gold[key], strict=True)
                    )
                return [{"model": m, "id": key, "original": status, "checks": checks} for m in jobs[job]]

            for batch in pool.map(check, [job for job in jobs if tasks[job[0]]["group"] == group]):
                rows.extend(batch)
            sys.stderr.write(group + " complete\n")
    by = defaultdict(list)
    for row in rows:
        m = row["model"]
        for k in ("all", m, m.split("/")[0], tasks[row["id"]]["topic"]):
            by[k].append(row)
    return {"summary": {k: summarize(v, labels) for k, v in by.items()}, "cases": labels, "rows": rows}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        sys.stdout.write(json.dumps(run(Path(tmp) / "quiz"), indent=2, allow_nan=False) + "\n")
