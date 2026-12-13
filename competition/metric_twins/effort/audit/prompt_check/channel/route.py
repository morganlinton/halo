"""Replay fixed fallback choices. The decision function never reads scoring results."""

import json
import sys
from collections import Counter
from pathlib import Path

from .....evaluate import equivalent, unwrap
from ...log_sweep.six.fresh import invariants as inv
from ...log_sweep.six.fresh.design import answers, panels
from ..score import sql

RULES = ("never", "execution", "shape", "invariants", "original", "alternative", "either")


def decisions(key, text, logs):
    layout, n, _ = key.split("/")
    n = int(n)
    unit = "count" if n in inv.COUNT else "cost" if n in inv.COST else "rate"
    checks = [inv.inspect(layout, rows, unwrap(text), unit) for rows in logs]
    raw = [c["values"]["shape"] for c in checks]
    error = any("error" in r for r in raw)
    shape = any("shape" in c["failed"] for c in checks)
    violations = any(c["failed"] for c in checks)
    exact = [
        "error" in v or not equivalent(v, {"columns": 3, "rows": answers(rows)[n]}, False)
        for rows, v in zip(logs, raw, strict=True)
    ]
    return dict(zip(RULES, (False, error, shape, violations, *exact, any(exact)), strict=True))


def status(checks):
    s = checks[129:]
    if len(s) != 128:
        raise ValueError("Scoring histories missing")
    return "invalid" if "e" in s else "wrong" if "x" in s else "correct"


def summarize(chosen):
    counts = Counter()
    paired = Counter()
    tokens = 0
    for key, (grade, used) in chosen.items():
        counts[grade] += 1
        tokens += used
        layout, n, _ = key.split("/")
        paired[layout, int(n) // 2] += grade == "correct"
    return {
        **{k: counts[k] for k in ("correct", "wrong", "invalid")},
        "pairs": sum(n == 4 for n in paired.values()),
        "tokens": tokens,
    }


def route(first, long, retry):
    if first.keys() != long.keys() or not retry <= first.keys():
        raise ValueError("Unmatched requests")
    picks = {k: (long[k][0], v[1] + long[k][1]) if k in retry else v for k, v in first.items()}
    before, after = summarize(first), summarize(long)
    p = len(retry) / len(first)
    expected = (1 - p) * before["correct"] + p * after["correct"]
    result = summarize(picks)
    return {
        **result,
        "retry": sorted(retry),
        "gained": sum(first[k][0] != "correct" and long[k][0] == "correct" for k in retry),
        "lost": sum(first[k][0] == "correct" and long[k][0] != "correct" for k in retry),
        "random_correct": expected,
        "random_tokens": before["tokens"] + p * after["tokens"],
        "promising": result["tokens"] < after["tokens"]
        and result["correct"] >= after["correct"]
        and result["pairs"] >= after["pairs"]
        and result["wrong"] <= after["wrong"]
        and result["correct"] > expected,
    }


def records(folder, name, mode):
    return {
        r["id"].split("/", 1)[1]: r
        for r in sql.load(folder / (name + ".jsonl"))
        if r["id"].startswith(mode + "/") and int(r["id"].split("/")[2]) >= 8
    }


def grades(folder, model, mode, rows):
    data = json.loads((folder / "report.json").read_text())[mode]["models"][model]["records"]
    return {k: (status(data[k]), v["tokens"]) for k, v in rows.items()}


def run(root):
    pool, best = panels()
    short = root / "results"
    extended = root / "extended"
    inputs = {m: records(short, m, "direct") for m in ("base", "selected")}
    choices = {
        m: {k: decisions(k, r["output"], [pool[0], pool[best]]) for k, r in rows.items()} for m, rows in inputs.items()
    }
    long = grades(extended, "base", "free", records(extended, "base", "free"))
    if len(long) != 32:
        raise ValueError("Incomplete panel")
    out = {"long": summarize(long)}
    for m, rows in inputs.items():
        first = grades(short, m, "direct", rows)
        out[m] = {rule: route(first, long, {k for k, v in choices[m].items() if v[rule]}) for rule in RULES}
    return out


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2) + "\n")
