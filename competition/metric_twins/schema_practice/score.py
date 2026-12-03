"""Replay development predictions and count failures without exposing raw SQLite errors."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from ..evaluate import execute, grade, unwrap
from ..paraphrases.score import reports


def compact(dev, predictions, report):
    tasks = [json.loads(line) for line in (dev / "dev.jsonl").read_text().splitlines()]
    outputs = {r["id"]: r["output"] for r in map(json.loads, predictions.read_text().splitlines())}
    by_layout = defaultdict(Counter)
    errors = Counter()
    items = {t["pair"]: t for t in tasks if t["contract"]["metric"] == "item"}
    passed = {d["id"] for d in report["details"] if d["status"] == "correct"}
    for t, d in zip(tasks, report["details"], strict=True):
        if t["id"] != d["id"]:
            raise ValueError("Misaligned score")
        counts = by_layout[t["schema_family"]]
        counts["valid"] += int(d["valid_sql"])
        counts[t["contract"]["metric"]] += int(d["status"] == "correct")
        if t["contract"]["metric"] == "whole":
            item = items[t["pair"]]
            counts["pairs"] += int(t["id"] in passed and item["id"] in passed)
            counts["whole_answered_as_item"] += int(
                d["status"] == "wrong_result" and grade(dev, item, outputs[t["id"]])[0] == "correct"
            )
        if d["status"] == "invalid_sql":
            result = execute([dev / t["fixtures"][0]], unwrap(outputs[t["id"]]))[0]
            errors[result.get("reason", "other_invalid")] += 1
        elif d["status"] != "correct":
            errors[d["status"]] += 1
    summary = report["summary"]
    return {
        "pairs": summary["answerable_pair_accuracy"]["correct"],
        "consistent": report["robustness"]["both_all_four"],
        **{k: sum(c[k] for c in by_layout.values()) for k in ("item", "whole", "valid")},
        "by_layout": by_layout,
        "errors": errors,
    }


def replay(dev, folder, seed, exposures=("fixed", "rotate"), *, arms=None):
    out = folder / "scores"
    reports(dev, folder, out, seed, exposures, arms=arms)
    rows = {}
    for path in sorted(out.glob("*-score.json")):
        name = path.name.removesuffix("-score.json")
        rows[name] = compact(dev, folder / (name + ".jsonl"), json.loads(path.read_text()))
    (folder / "comparison.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dev", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("seed", type=int)
    parser.add_argument("--columns", action="store_true")
    args = parser.parse_args()
    replay(args.dev, args.folder, args.seed, ("columns",) if args.columns else ("fixed", "rotate"))
