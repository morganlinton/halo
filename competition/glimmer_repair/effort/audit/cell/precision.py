"""Post-hoc sensitivity to four-decimal rounding. Leave the frozen scores untouched."""

import json
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ....evaluate import execute, unwrap
from ..witness.scope_score import read
from .field import fixtures, grade, prompts


def within(answer, truth):
    if grade(answer, truth)[1] is None:
        return False
    got = dict(answer["rows"])
    return all(abs(got[k] - v) <= 0.000050000001 for k, v in zip("AB", truth, strict=True))


def run(path, folder):
    ids = [p["id"] for p in prompts()]
    arms = {}
    for p in sorted(folder.glob("*.jsonl")):
        if p.stem == "prompts":
            continue
        rows = read(p)
        if [r["id"] for r in rows] != ids:
            raise ValueError(p)
        arms[p.stem] = [(i, unwrap(r["output"])) for i, r in enumerate(rows)]
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        tests = fixtures(path, Path(tmp))

        def score(item):
            i, sql = item
            count = 0
            for start in range(0, len(tests), 8):
                batch = tests[start : start + 8]
                answers = execute([p for p, _ in batch], sql)
                count += sum(within(a, t[i]) for a, (_, t) in zip(answers, batch, strict=True))
            return count

        keys = sorted({k for items in arms.values() for k in items})
        scores = dict(zip(keys, pool.map(score, keys), strict=True))
    return {name: {ids[i]: scores[i, sql] for i, sql in items} for name, items in arms.items()}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1]), Path(sys.argv[2])), indent=2) + "\n")
