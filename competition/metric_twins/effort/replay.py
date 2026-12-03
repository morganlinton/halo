"""Build an offline explorer from recorded workflow predictions."""

import argparse
import json
from pathlib import Path

from ..evaluate import equivalent, execute, reference, unwrap
from .grade import load
from .workflows import HERE, LAYOUTS, schema


def build(root, files, output, split="dev"):
    pairs = {}
    for path in files:
        tasks, predictions = load(root, path, split)
        for task in tasks:
            pair = pairs.setdefault(task["pair"], {})
            paths = [root / f for f in task["fixtures"]]
            question = pair.setdefault(
                task["id"],
                {
                    "schema": task["schema"],
                    "key": LAYOUTS[task["schema_family"]][2],
                    "question": task["question"],
                    "sql": task["sql"],
                    "models": {},
                    "logs": {},
                },
            )
            answer = predictions[task["id"]]
            results = execute(paths, unwrap(answer))
            model = question["models"][path.stem] = {"sql": answer, "results": {}}
            for db, actual in zip(paths, results, strict=True):
                gold = reference(db, task["sql"])
                model["results"][db.stem] = {
                    "actual": actual,
                    "correct": "rows" in actual and equivalent(actual, gold, False),
                }
                if db.stem not in question["logs"]:
                    _, source, fields = schema(task["schema_family"])
                    query = f"SELECT {','.join(fields[1:])},{question['key']} FROM {source} WHERE {fields[0]}='{task['contract']['repository']}' ORDER BY 1,2,3,4"
                    question["logs"][db.stem] = {"gold": gold["rows"], "events": reference(db, query)["rows"]}
    template = (HERE / "replay.html").read_text()
    output.write_text(template.replace("/*DATA*/", json.dumps(pairs).replace("<", r"\u003c")))
    return pairs


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    build(args.root, args.files, args.output, args.split)
