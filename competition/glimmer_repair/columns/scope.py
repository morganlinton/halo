"""Check both directions of scope confusion using all four stores."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from ..evaluate import grade
from ..schema_practice.compare import SEEDS


def audit(dev, root):
    tasks = list(map(json.loads, (dev / "dev.jsonl").read_text().splitlines()))
    twins = {(t["pair"], t["contract"]["metric"]): t for t in tasks}
    counts = {}
    for seed in SEEDS:
        folder = root / f"seed-{seed}"
        for name in ("base", f"columns-vanilla-{seed}", f"columns-paired-{seed}"):
            if name == "base" and seed != SEEDS[0]:
                continue
            outputs = {
                r["id"]: r["output"] for r in map(json.loads, (folder / f"{name}.jsonl").read_text().splitlines())
            }
            details = json.loads((folder / "scores" / f"{name}-score.json").read_text())["details"]
            by_layout = defaultdict(Counter)
            for t, d in zip(tasks, details, strict=True):
                if t["id"] != d["id"]:
                    raise ValueError("Misaligned predictions")
                metric = t["contract"]["metric"]
                opposite = "whole" if metric == "item" else "item"
                label = d["status"]
                if (
                    label == "wrong_result"
                    and grade(dev, twins[t["pair"], opposite], outputs[t["id"]])[0] == "correct"
                ):
                    label = f"{metric}_as_{opposite}"
                if label == "wrong_result" and t["schema_family"] == "quantity_book":
                    # Diagnostic references only. Never count these matches as correct.
                    for candidate, reason in (
                        (t, "unit_price_only"),
                        (twins[t["pair"], opposite], "unit_price_and_swapped_scope"),
                    ):
                        sql = candidate["sql"]
                        if sql.count("unit_cents*unit_count") != 1:
                            raise ValueError("Unexpected quantity reference")
                        alternate = {**candidate, "sql": sql.replace("unit_cents*unit_count", "unit_cents")}
                        if grade(dev, alternate, outputs[t["id"]])[0] == "correct":
                            label = reason
                            break
                by_layout[t["schema_family"]][label] += 1
            counts[name] = by_layout
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dev", type=Path)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(audit(args.dev, args.root), indent=2) + "\n")
