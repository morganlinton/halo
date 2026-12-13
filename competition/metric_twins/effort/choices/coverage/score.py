"""Separate the model's source choice from deterministic set arithmetic and grading."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from ..evidence.score import read
from .build import ARMS, SEEDS, corpus, decision, truth


def reconcile(roster, lists, selected):
    """Only public IDs enter this function. No correctness flags or gold decisions."""
    known = set()
    for name in selected:
        known.update(lists[name])
    return set(roster) - known


def selection(tokens, allowed):
    if tokens == ["NONE"]:
        return set()
    if not tokens or len(set(tokens)) != len(tokens) or not set(tokens) <= set(allowed):
        return None
    return set(tokens)


def interpret(arm, raw, roster, lists):
    tokens = raw.upper().split()
    if arm == "direct":
        return (
            (tokens[0], None, None)
            if len(tokens) == 1 and tokens[0] in ("COMPLETE", "MISSING")
            else (None, None, None)
        )
    if arm == "witness":
        gaps = selection(tokens[:-1], map(str, roster))
        if gaps is None or tokens[-1] != decision(gaps):
            return None, None, None
        return tokens[-1], set(map(int, gaps)), None
    selected = selection(tokens, lists)
    if selected is None:
        return None, None, None
    gaps = reconcile(roster, lists, selected)
    return decision(gaps), gaps, selected


def assess(row, arm, raw):
    lists = {k: v["ids"] for k, v in row["feeds"].items()}
    label, gaps, selected = interpret(arm, raw, row["roster"], lists)
    valid, missing = truth(row)
    correct = label == decision(missing)
    return {
        "decision": correct,
        "exact_gaps": gaps == missing,
        "exact_sources": selected == valid,
        "invalid": label is None,
        "false_complete": label == "COMPLETE" and bool(missing),
        "false_missing": label == "MISSING" and not missing,
        "lucky": correct and selected is not None and selected != valid,
    }


def score(arm, pred, data=None):
    if data is None:
        data = corpus(True)
    if set(pred) != {row["id"] for row in data}:
        raise ValueError("Wrong prediction IDs")
    totals = Counter()
    groups = defaultdict(list)
    kinds = {}
    for row in data:
        key = row["id"].split("/")[0]
        flags = assess(row, arm, pred[row["id"]])
        totals.update(flags)
        groups[key].append(flags)
        kinds[key] = row["kind"]
    pairs = {}
    for metric in ["decision", "exact_gaps", "exact_sources"]:
        if metric == "exact_gaps" and arm == "direct":
            continue
        if metric == "exact_sources" and arm in ("direct", "witness"):
            continue
        passed = sorted((k for k, items in groups.items() if all(v[metric] for v in items)), key=int)
        pairs[metric] = {"count": len(passed), "by_kind": dict(Counter(kinds[k] for k in passed)), "passed": passed}
    if arm == "direct":
        del totals["exact_gaps"]
    if arm in ("direct", "witness"):
        del totals["exact_sources"]
        del totals["lucky"]
    return {"questions": dict(totals), "pairs": pairs}


def report(root, data=None):
    runs = {f"base-{arm}": score(arm, read(root / f"base-{arm}.jsonl"), data) for arm in ARMS}
    for seed in SEEDS:
        for arm in (*ARMS, "paired", "shuffled"):
            name = f"{arm}-{seed}"
            runs[name] = score(arm, read(root / (name + ".jsonl")), data)
    return runs


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    sys.stdout.write(json.dumps(report(p.parse_args().root), indent=2) + "\n")
