"""Compare ten-row checks with independently generated longer histories."""

import json
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ......evaluate import equivalent, execute, reference, unwrap
from .design import DDL, answers, panels, prompts, rank, reference_sql, write

SHA = "273c938a3c92f9ccc992e12d4280e399cc976ce3bf9a6f712c581585dc0ee51e"


def load(path):
    return [json.loads(s) for s in path.read_text().splitlines()]


def build(root):
    rows, best = panels()
    paths = {k: [] for k in DDL}
    expected = []
    for j, log in enumerate(rows):
        gold = [{"columns": 3, "rows": g} for g in answers(log)]
        expected.append(gold)
        for layout in DDL:
            p = root / f"{layout}-{j}.sqlite"
            write(p, layout, log)
            paths[layout].append(p)
            for i, g in enumerate(gold):
                if not equivalent(reference(p, reference_sql(layout, i)), g, False):
                    raise ValueError((layout, j, i))
    return paths, expected, best, rows[best]


def summarize(records, best):
    wrong = [v for v in records.values() if "e" not in v[129:] and "x" in v[129:]]
    good = [v for v in records.values() if set(v[129:]) == {"."}]

    def check(i):
        return {
            "caught": sum(v[i] != "." for v in wrong),
            "missed": sum(v[i] == "." for v in wrong),
            "alarms_on_passes": sum(v[i] != "." for v in good),
            "errors": sum(v[i] == "e" for v in wrong + good),
        }

    groups = {}
    for key, v in records.items():
        layout, n, _ = key.split("/")
        groups.setdefault((layout, int(n) // 2), []).append(set(v[129:]) == {"."})
    if any(len(v) != 4 for v in groups.values()):
        raise ValueError("Incomplete pair")
    comparisons = [check(i) for i in range(1, 129)]
    return {
        "pairs": sum(all(v) for v in groups.values()),
        "correct": len(good),
        "wrong": len(wrong),
        "invalid": len(records) - len(good) - len(wrong),
        "original": check(0),
        "chosen": check(best),
        "mean": {k: sum(r[k] for r in comparisons) / 128 for k in check(0)},
    }


def run(folder):
    if (
        json.loads((folder / "weights.json").read_text()) != {"selected": SHA}
        or load(folder / "prompts.jsonl") != prompts()
    ):
        raise ValueError("Weights or prompts differ")
    return evaluate_outputs({model: load(folder / (model + ".jsonl")) for model in ("base", "selected")})


def evaluate_outputs(predictions, *, changed_only=False):
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        paths, gold, best, chosen = build(Path(tmp))
        jobs = {}

        def check(job):
            layout, n, sql = job
            actual = []
            for i in range(0, len(gold), 8):
                actual.extend(execute(paths[layout][i : i + 8], sql))
            return "".join(
                "e" if "error" in a else "." if equivalent(a, g[n], False) else "x"
                for a, g in zip(actual, gold, strict=True)
            )

        runs = {}
        for model in ("base", "selected"):
            rows = predictions[model]
            if [r["id"] for r in rows] != [
                r["id"] for r in prompts() if not changed_only or int(r["id"].split("/")[1]) >= 8
            ]:
                raise ValueError(model)
            keys = {}
            for r in rows:
                layout, n, _ = r["id"].split("/")
                job = (layout, int(n), unwrap(r["output"]))
                if job not in jobs:
                    jobs[job] = pool.submit(check, job)
                keys[r["id"]] = job
            records = {k: jobs[j].result() for k, j in keys.items()}
            summary = {
                name: summarize({k: v for k, v in records.items() if int(k.split("/")[1]) // 8 == i}, best)
                for i, name in enumerate(("familiar", "changed"))
                if not changed_only or i == 1
            }
            runs[model] = {"summary": summary, "records": records}
        return {"chosen_index": best, "rank": rank(chosen), "log": chosen, "models": runs}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2, allow_nan=False) + "\n")
