"""Lock retry decisions on the ten attempts before constructing any scoring log."""

import json
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ......evaluate import equivalent, execute, reference, unwrap
from ....log_sweep.six.fresh import design as prior
from ..route import route, sql, summarize
from .design import DDL, prompts, write


def gold(layout, n):
    source = "ledger" if layout == "invoice" else "runs JOIN profiles USING(profile_id)"
    view = f"(SELECT project AS space,agent AS engine,reasoning AS effort,defect AS ticket,iteration AS ordinal,checks AS outcome,disposition AS reviewed,cents FROM {source})"
    return prior.reference_sql("receipt", n).replace(" FROM traces ", f" FROM {view} ")


def build(root, logs):
    paths = {k: [] for k in DDL}
    expected = []
    for i, rows in enumerate(logs):
        values = {n: {"columns": 3, "rows": v} for n, v in enumerate(prior.answers(rows)) if n >= 8}
        expected.append(values)
        for layout in DDL:
            p = root / f"{layout}-{i}.sqlite"
            write(p, layout, rows)
            paths[layout].append(p)
            for n, v in values.items():
                if not equivalent(reference(p, gold(layout, n)), v, False):
                    raise ValueError((layout, i, n))
    return paths, expected


def read(folder, name):
    rows = sql.load(folder / (name + ".jsonl"))
    prefix = "free/" if name == "long" else "direct/"
    if [r["id"] for r in rows] != [prefix + p["id"] for p in prompts()]:
        raise ValueError(name)
    return {r["id"][len(prefix) :]: r for r in rows}


def grade_rows(inputs, built):
    paths, expected = built

    def one(item):
        k, r = item
        layout, n, _ = k.split("/")
        values = []
        for i in range(0, len(expected), 8):
            values.extend(execute(paths[layout][i : i + 8], unwrap(r["output"])))
        return "".join(
            "e" if "error" in v else "." if equivalent(v, g[int(n)], False) else "x"
            for v, g in zip(values, expected, strict=True)
        )

    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(zip(inputs, pool.map(one, inputs.items()), strict=True))


def outcomes(records, inputs):
    return {
        k: ("invalid" if "e" in s else "wrong" if "x" in s else "correct", inputs[k]["tokens"])
        for k, s in records.items()
    }


def run(folder):
    if (folder / "weights.txt").read_text().strip() != sql.SHA:
        raise ValueError("Adapter mismatch")
    short = {name: read(folder, name) for name in ("base", "selected")}
    pool, best = prior.panels()
    if best != 77:
        raise ValueError("Changed routing example")
    with tempfile.TemporaryDirectory() as tmp:
        small = build(Path(tmp), [pool[best]])
        choices = {name: grade_rows(rows, small) for name, rows in short.items()}
    with tempfile.TemporaryDirectory() as tmp:
        scoring = build(Path(tmp), [prior.sample(i, False) for i in range(50000, 50128)])
        long = read(folder, "long")
        detailed = {name: grade_rows(rows, scoring) for name, rows in {**short, "long": long}.items()}
    fallback = outcomes(detailed["long"], long)
    result = {"long": summarize(fallback)}
    for name, rows in short.items():
        first = outcomes(detailed[name], rows)
        result[name] = {
            label: route(first, fallback, {k for k, s in choices[name].items() if s in triggers})
            for label, triggers in [("never", ()), ("execution", ("e",)), ("exact", ("e", "x"))]
        }
    return {"summary": result, "tiny": choices, "scoring": detailed}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2) + "\n")
