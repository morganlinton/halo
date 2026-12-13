"""CI check for one scalar dashboard query against a chosen event metric."""

import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

from ....evaluate import equivalent, execute
from .design import TOPICS, TRAIN_WORDS, check, ddl, histories, oracle, queries, records

DEFAULT = ("events", "issue_id", "event_id", "passed", "approved")
METRICS = [f"{name}/{side}" for name in TOPICS for side in (0, 1)]


def audit(sql, metric, domain=DEFAULT, save=None):
    if (
        len(domain) != 5
        or len({x.lower() for x in domain}) != 5
        or not all(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", x) for x in domain)
    ):
        raise ValueError("Use five distinct simple SQLite identifiers")
    if metric not in METRICS:
        raise ValueError(metric)
    name, index = metric.split("/")
    t, s = TOPICS.index(name), int(index)
    _, g, i, a, b = domain
    result = {
        "metric": metric,
        "question": TRAIN_WORDS[t][s].format(a=a, b=b),
        "group": g,
        "chronology": i,
        "schema": ddl(domain),
        "reference_sql": queries(domain)[t][s],
    }
    examples = sorted(histories(), key=len)
    with tempfile.TemporaryDirectory() as tmp:
        for start in range(0, len(examples), 8):
            batch = examples[start : start + 8]
            paths = [Path(tmp) / str(start + j) for j in range(len(batch))]
            for path, rows in zip(paths, batch, strict=True):
                check(domain, rows, path=path)
            for j, (path, rows, answer) in enumerate(zip(paths, batch, execute(paths, sql), strict=True)):
                expected = {"columns": 1, "rows": [[oracle(rows)[t][s]]]}
                if "error" in answer or not equivalent(answer, expected, False):
                    if save is not None:
                        with save.open("xb") as out, path.open("rb") as source:
                            shutil.copyfileobj(source, out)
                    return {
                        **result,
                        "status": "error" if "error" in answer else "mismatch",
                        "first_failure": start + j,
                        "rows": records(rows),
                        "expected": expected,
                        "actual": answer,
                    }
    return {**result, "status": "passed", "fixtures": len(examples)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metric", choices=METRICS)
    parser.add_argument("sql", type=Path, help="File containing one read-only SQLite query")
    parser.add_argument("--names", nargs=5, default=DEFAULT, metavar=("TABLE", "GROUP", "TIME", "FLAG_A", "FLAG_B"))
    parser.add_argument("--save", type=Path, help="New SQLite file for the first failure")
    args = parser.parse_args()
    report = audit(args.sql.read_text(), args.metric, args.names, args.save)
    sys.stdout.write(json.dumps(report, indent=2) + "\n")
    return {"passed": 0, "mismatch": 1, "error": 2}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
