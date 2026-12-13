"""Check SQL behavior under log changes without supplying a numeric answer."""

import json
import math
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ......evaluate import execute, unwrap
from .design import panels, write
from .score import load

TARGET = "zephyr-1"
COUNT = {0, 1, 2, 3, 8, 9}
COST = {4, 5, 12, 13, 14, 15}


def variants(rows):
    target = [r for r in rows if r[0] == TARGET]
    return {
        "shape": rows,
        "reverse": list(reversed(rows)),
        "rename": [(r, "m/" + m, "e/" + e, "i/" + k, *rest) for r, m, e, k, *rest in rows],
        "repository": [*rows, *(("other", *v[1:]) for v in target)],
        "setting": [*rows, *((r, "copy/" + m, *rest) for r, m, *rest in target)],
        "issues": [*rows, *((r, m, e, "copy/" + k, *rest) for r, m, e, k, *rest in target)],
        "prices": [(*v[:-1], 3 * v[-1]) for v in rows],
        "failures": [*rows, *((TARGET, "new", "deep", "a", i, 0, 0, 11) for i in (1, 2, 3))],
    }


def values(rows, result):
    if result.get("columns") != 3:
        return None
    keys = {(m, e) for r, m, e, *_ in rows if r == TARGET}
    out = {}
    for m, e, v in result["rows"]:
        if not isinstance(m, str) or not isinstance(e, str) or (m, e) in out:
            return None
        if v is not None and (type(v) not in (int, float) or not math.isfinite(v)):
            return None
        out[m, e] = v
    return out if out.keys() == keys else None


def agrees(change, unit, base, actual):
    if actual is None:
        return False
    if change == "shape" or base is None:
        return True
    multiplier = 2 if change == "issues" and unit == "count" else 3 if change == "prices" and unit == "cost" else 1
    tolerance = 0.000200001 if multiplier == 3 else 1e-8
    for (m, e), v in actual.items():
        if change == "failures" and (m, e) == ("new", "deep"):
            continue
        if change == "rename":
            m, e = m[2:], e[2:]
        if change == "setting":
            m = m.removeprefix("copy/")
        expected = base[m, e]
        if expected is None or v is None:
            if expected is not v:
                return False
        elif abs(expected * multiplier - v) > tolerance:
            return False
    return True


def inspect(layout, rows, sql, unit):
    if unit not in ("count", "cost", "rate"):
        raise ValueError(unit)
    cases = variants(rows)
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for k, v in cases.items():
            p = Path(tmp) / k
            write(p, layout, v)
            paths.append(p)
        results = dict(zip(cases, execute(paths, sql), strict=True))
    observed = {k: values(cases[k], r) for k, r in results.items()}
    failed = [k for k, v in observed.items() if not agrees(k, unit, observed["shape"], v)]
    return {"failed": failed, "errors": [k for k, r in results.items() if "error" in r], "values": results}


def summarize(rows):
    out = {}
    for kind in ("correct", "wrong"):
        counts = Counter()
        for v in rows.values():
            if v["grade"] != kind:
                continue
            counts["total"] += 1
            for label in ("original", "chosen", "both"):
                checks = [v[k] for k in ("original", "chosen")] if label == "both" else [v[label]]
                flags = set().union(*(r["failed"] for r in checks))
                for flag in [*sorted(flags), "any" if flags else "none"]:
                    counts[label + "/" + flag] += 1
                counts[label + "/execution_error"] += int(any(r["errors"] for r in checks))
            counts["either_exact"] += v["exact"]
        out[kind] = dict(counts)
    return out


def run(folder):
    report = json.loads((folder / "report.json").read_text())
    pool, best = panels()
    if best != report["chosen_index"]:
        raise ValueError("Unexpected design")
    out = {}
    with ThreadPoolExecutor(max_workers=3) as workers:
        for model, run in report["models"].items():
            inputs = {r["id"]: unwrap(r["output"]) for r in load(folder / (model + ".jsonl"))}
            groups = {"familiar": {}, "changed": {}}
            for key, checks in run["records"].items():
                if "e" in checks[129:]:
                    continue
                layout, n, _ = key.split("/")
                n = int(n)
                unit = "count" if n in COUNT else "cost" if n in COST else "rate"
                group = groups["changed" if n >= 8 else "familiar"]
                group[key] = {
                    "grade": "wrong" if "x" in checks[129:] else "correct",
                    "exact": any(checks[i] != "." for i in (0, best)),
                }
                for label, i in (("original", 0), ("chosen", best)):
                    group[key][label] = workers.submit(inspect, layout, pool[i], inputs[key], unit)
            for name, group in groups.items():
                for row in group.values():
                    for label in ("original", "chosen"):
                        row[label] = row[label].result()
                out[model + "/" + name] = {"summary": summarize(group), "records": group}
    return out


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), allow_nan=False, sort_keys=True) + "\n")
