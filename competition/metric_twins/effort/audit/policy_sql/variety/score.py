"""Compare the frozen projection adapters with the new training mix and original Glimmer."""

import json
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .....evaluate import unwrap
from .....generate import dump_rows
from ....grade import grade
from ....rehearse import science_score
from ...contracts.score import subset
from ...retry_lab.score import answers
from ...witness.scope_score import read
from ..language import compile_query
from ..score import evaluate
from . import check, data
from .design import LAYOUT


def convert(text):
    try:
        return compile_query(LAYOUT, unwrap(text))
    except ValueError:
        return None


def summary(details):
    good = {k for k, v in details.items() if v["passed"]}
    solved = [
        (m, j)
        for m in range(2)
        for j in range(6)
        if all(f"fresh/0/{m}/{2 * j + s}/{w}" in good for s in (0, 1) for w in (0, 1))
    ]
    return {
        "pairs": len(solved),
        "solved": solved,
        "single": len(good),
        "totals": dict(sum((Counter(v["counts"]) for v in details.values()), Counter())),
    }


def run(folder):
    check.verify()
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        root = Path(tmp)
        data.build(root / "build", [])
        prompts = read(root / "build/prompts.jsonl")
        outputs = {}
        for seed in ("41", "42", "43"):
            p = folder / seed
            if read(p / "sql-prompts.jsonl") != prompts:
                raise ValueError("Changed questions")
            original = json.loads((folder.parents[1] / "results" / seed / "weights.json").read_text())
            hashes = json.loads((p / "weights.json").read_text())
            if hashes["projection-" + seed] != original["projection"]:
                raise ValueError("Changed control adapter")
            for label in (["base", "selected"] if seed == "41" else []) + ["projection-" + seed, "variety"]:
                rows = read(p / (label + ".jsonl"))
                if [r["id"] for r in rows] != [r["id"] for r in prompts] + list(answers()):
                    raise ValueError(label)
                outputs[label if label != "variety" else label + "-" + seed] = {r["id"]: r["output"] for r in rows}
        suites = {("fresh", 0): check.tests(root)}
        queries = {
            n: {k: convert(v) for k, v in rows.items() if k.startswith("fresh/")} for n, rows in outputs.items()
        }
        jobs = list(dict.fromkeys(item for items in queries.values() for item in items.items()))
        results = dict(zip(jobs, pool.map(lambda item: evaluate(suites, item), jobs), strict=True))
        reports = {}
        for name, items in queries.items():
            details = {k: results[k, v] for k, v in items.items()}
            path = root / (name + ".jsonl")
            dump_rows(path, subset(outputs[name], "dev"))
            dev = grade(root / "build/prior/dev", path)
            reports[name] = {
                **summary(details),
                "details": details,
                "dev": dev,
                "arc": science_score(answers(), {k: outputs[name][k] for k in answers()}),
            }
        return reports


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2, allow_nan=False) + "\n")
