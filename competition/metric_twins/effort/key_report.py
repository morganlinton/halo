"""Replay each prediction in the SQLite sandbox, including every historical control."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from ..evaluate import grade, score
from ..questions import messages
from .grade import rows
from .key_mix import HERE, cohorts
from .report import ARMS, hits


def verify(tasks, predictions):
    ids = [t["id"] for t in tasks]
    if not ids or len(set(ids)) != len(ids) or ids != [p["id"] for p in predictions]:
        raise ValueError("Missing, repeated or out-of-order predictions")
    return {p["id"]: p["output"] for p in predictions}


def verify_prompts(groups):
    frozen = json.loads((HERE / "key_mix.json").read_text())["sha256"]
    for name, tasks in [("prompts", sum(groups.values(), [])), ("glossary", groups["glossary"])]:
        data = "".join(json.dumps({"id": t["id"], "messages": messages(t)}, ensure_ascii=False) + "\n" for t in tasks)
        if hashlib.sha256(data.encode()).hexdigest() != frozen[name + ".jsonl"]:
            raise ValueError("Prompt drift")


def measure(dev, tasks, predictions):
    result = score(dev, tasks, predictions)
    repaired = []
    for t, d in zip(tasks, result["details"], strict=True):
        if d["status"] != "wrong_result" or t["schema_family"] != "outcomes":
            continue
        # A narrow diagnostic for the previously observed SQL form. Never replace a scored prediction.
        sql = predictions[t["id"]]
        changed = re.sub(r"\b(THEN|DISTINCT)(\s+)call_key\b", r"\1\2problem", sql, flags=re.I)
        if changed != sql and grade(dev, t, changed)[0] == "correct":
            repaired.append(t["id"])
    return {
        "pairs": sorted(hits(result)),
        "summary": result["summary"],
        "fixed_by_counted_id_edit": repaired,
        "misses": {d["id"]: d["status"] for d in result["details"] if d["status"] != "correct"},
    }


def run(dev, path):
    groups = cohorts(dev)
    verify_prompts(groups)
    old = path.stem.startswith("old-")
    pred = rows(path)
    if old:
        name = path.stem.removeprefix("old-")
        pred = (
            rows(HERE / "results/original" / f"{name}.jsonl") + rows(HERE / "results/wording" / f"{name}.jsonl") + pred
        )
    if path.stem == "base":
        archived = rows(HERE / "results/original/base.jsonl") + rows(HERE / "results/wording/base.jsonl")
        baseline_matches = sum(a == b for a, b in zip(archived, pred[: len(archived)], strict=True))
    outputs = verify(sum(groups.values(), []), pred)
    parts = {
        "original": groups["original"],
        **{k: [t for t in groups["wording"] if t["id"].startswith(k + "/")] for k in ("alternate", "cents")},
        "glossary": groups["glossary"],
    }
    report = {k: measure(dev, ts, {t["id"]: outputs[t["id"]] for t in ts}) for k, ts in parts.items()}
    report["robust"] = sorted(set(report["original"]["pairs"]) & set(report["alternate"]["pairs"]))
    if path.stem == "base":
        report["identical_to_archived_out_of_72"] = baseline_matches
    return report


def combine(runs):
    aggregate = {}
    for prefix in ("old-vanilla", "old-paired", "vanilla", "paired"):
        sets = [set(runs[f"{prefix}-{seed}"]["robust"]) for seed in (41, 42, 43)]
        aggregate[prefix] = {
            "per_seed": list(map(len, sets)),
            "total_out_of_48": sum(map(len, sets)),
            "all_seeds": sorted(set.intersection(*sets)),
        }
    changes = {}
    for arm in ARMS[1:]:
        before = set(runs["old-" + arm]["robust"])
        after = set(runs[arm]["robust"])
        changes[arm] = {"gained": sorted(after - before), "lost": sorted(before - after)}
    return {"aggregate": aggregate, "changes": changes, "runs": runs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dev", type=Path)
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    path = args.path
    if path.is_dir():
        names = ARMS + ["old-" + a for a in ARMS[1:]]
        result = combine({a: run(args.dev, path / f"{a}.jsonl") for a in names})
    else:
        result = run(args.dev, path)
    sys.stdout.write(json.dumps(result, indent=2) + "\n")
