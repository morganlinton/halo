"""Replay prompt sensitivity with the original scorers."""

import json
import sys
import tempfile
from pathlib import Path

from ....evaluate import execute, unwrap
from ..log_sweep.six.fresh import score as sql
from ..log_sweep.six.fresh.design import panels, write
from ..log_sweep.six.fresh.invariants import values
from ..policy_sql.clarify.verifier import score as arithmetic
from .design import FRESH, MODES, POLICY, data, hashes, requests


def by_prompt(folder):
    expected = hashes()
    if json.loads((folder / "weights.json").read_text()) != expected:
        raise ValueError("Weights changed")
    ordered = [r["id"] for r in requests()]
    result = {mode: {} for mode in ("sql", *MODES)}
    for name in ["base", *expected]:
        rows = sql.load(folder / (name + ".jsonl"))
        if [r["id"] for r in rows] != [
            k for k in ordered if name == "base" or k.startswith("sql/") == (name == "selected")
        ]:
            raise ValueError(name)
        for row in rows:
            mode, k = row["id"].split("/", 1)
            result[mode].setdefault(name, {})[k] = row["output"]
    return result


def shape(report, outputs):
    rows, best = panels()
    with tempfile.TemporaryDirectory() as tmp:
        out = {}
        for layout in ("receipt", "split"):
            paths = []
            for i in (0, best):
                path = Path(tmp) / f"{layout}-{i}"
                write(path, layout, rows[i])
                paths.append(path)
            for model, d in report["models"].items():
                for key, checks in d["records"].items():
                    kind, n, _ = key.split("/")
                    if kind != layout or "e" in checks[129:]:
                        continue
                    actual = execute(paths, unwrap(outputs[model][key]))
                    if any(values(rows[i], v) is None for i, v in zip((0, best), actual, strict=True)):
                        out.setdefault(model, []).append(key)
    return out


def anchors(outputs, old):
    keys = [k for k in outputs if k.startswith("quiz/")]
    values = [arithmetic.number(outputs[k]) for k in keys]
    return {
        "changed_text": sum(outputs[k] != old[k] for k in keys),
        "old_numbers": sum(v is not None and abs(v) in (10, 6, 16) for v in values),
        "new_numbers": sum(v is not None and abs(v) in (19, 8, 27) for v in values),
    }


def run(folder):
    by = by_prompt(folder)
    baseline = json.loads((FRESH / "results/report.json").read_text())
    original = {
        m: {r["id"]: r["output"] for r in sql.load(FRESH / "results" / (m + ".jsonl"))} for m in baseline["models"]
    }
    revised = sql.evaluate_outputs(
        {m: [{"id": k, "output": v} for k, v in rows.items()] for m, rows in by["sql"].items()}
    )
    out = {
        "sql": revised,
        "shape": {"original": shape(baseline, original), "explicit": shape(revised, by["sql"])},
        "arithmetic": {},
    }
    prep = {s: arithmetic.prepare(POLICY / "transfer/results", s) for s in data.SOURCES}
    for model in by["plain"]:
        arm, seed = ("base", "41") if model == "base" else model.split("-")
        old = {r["id"]: r["output"] for r in sql.load(POLICY / "verifier/results" / seed / (arm + ".jsonl"))}
        variants = {"original": old, **{m: by[m][model] for m in MODES}}
        out["arithmetic"][model] = {
            mode: {
                "quiz": arithmetic.quiz(rows),
                "anchors": anchors(rows, old),
                "downstream": {s: arithmetic.downstream(rows, s, prep[s]) for s in data.SOURCES},
            }
            for mode, rows in variants.items()
        }
    return out


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2, allow_nan=False) + "\n")
