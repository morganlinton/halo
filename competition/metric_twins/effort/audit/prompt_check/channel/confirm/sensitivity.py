"""Retrospective sensitivity to the trusted example. Keep all predictions fixed."""

import json
import sys
import tempfile
from collections import Counter
from itertools import combinations
from pathlib import Path

from . import score


def decisions(marks, indices):
    return {key for key, trace in marks.items() if any(trace[i] != "." for i in indices)}


def sweep(first, fallback, marks, count):
    hist = {key: Counter() for key in ("correct", "wrong", "invalid", "pairs", "tokens", "promising", "retries")}
    for indices in combinations(range(128), count):
        retry = decisions(marks, indices)
        point = score.route(first, fallback, retry)
        point["retries"] = len(retry)
        for key, counts in hist.items():
            counts[int(point[key])] += 1
    return {key: dict(sorted(counts.items())) for key, counts in hist.items()}


def run(folder):
    recorded = json.loads((folder / "report.json").read_text())
    pool, fixed = score.prior.panels()
    examples = pool[1:129]
    if fixed != 77 or len(set(map(tuple, examples))) != 128 or any(len(x) != 10 for x in examples):
        raise ValueError("Unexpected example pool")
    long = score.outcomes(recorded["scoring"]["long"], score.read(folder, "long"))
    if score.summarize(long) != recorded["summary"]["long"]:
        raise ValueError("Changed long baseline")
    result = {}
    with tempfile.TemporaryDirectory() as tmp:
        built = score.build(Path(tmp), examples)
        for name in ("base", "selected"):
            rows = score.read(folder, name)
            marks = score.grade_rows(rows, built)
            first = score.outcomes(recorded["scoring"][name], rows)
            if any(len(s) != 128 or set(s) - set(".xe") for s in marks.values()):
                raise ValueError("Incomplete checks")
            if {k: s[fixed - 1] for k, s in marks.items()} != recorded["tiny"][name]:
                raise ValueError("Changed fixed example")
            if score.route(first, long, decisions(marks, [fixed - 1])) != recorded["summary"][name]["exact"]:
                raise ValueError("Changed prospective result")
            result[name] = {
                "checks": marks,
                "one": sweep(first, long, marks, 1),
                "two": sweep(first, long, marks, 2),
            }
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2) + "\n")
