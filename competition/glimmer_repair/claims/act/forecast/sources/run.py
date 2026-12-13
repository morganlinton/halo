"""Fit one Halo adapter, evaluate one frozen model or replay its decisions offline."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from ...evidence.run import digest, train
from ...run import decoder, load_base, rollout
from ..scale.run import save
from ..scale.teacher import balance
from .world import TRAIN, Episode, read, sessions, teach

ARMS = ("plain", "predict")
SEEDS = (607, 613, 619)
CONDITIONS = ("normal", "swap", "blind", "backport", "masked_backport")


def lessons(arm):
    # Both directions see the same installation. Alternate pins within each family.
    rows = []
    counts = Counter()
    for item in sorted(read("train"), key=lambda r: r["id"]):
        family = item["family"]
        if family not in TRAIN:
            raise ValueError("Unexpected held-out family")
        installed = counts[family] % 2
        counts[family] += 1
        for side in (0, 1):
            rows.extend(teach(Episode(item, side, installed), arm))
    if set(counts) != set(TRAIN):
        raise ValueError("Missing training family")
    return rows


def fit(out, arm, seed):
    stats = balance(out, ARMS, lessons)
    if stats != read("training"):
        raise ValueError("Training drift")
    train(out, out, arm, seed, expected_steps=stats[arm]["rows"] // 18)


def score(path, condition):
    states = sessions("test", condition)
    for line in path.read_text().splitlines():
        row = json.loads(line)
        e = states[row["id"]]
        e.step(row["action"])
        if e.history[-1][1] != row["feedback"]:
            raise ValueError("Feedback mismatch")
    pairs = defaultdict(Counter)
    families = defaultdict(Counter)
    ids = {}
    for key, e in states.items():
        pair = key.split("/")[0]
        ids[pair] = e.f
        pairs[pair].update(e.grade())
    total = Counter()
    for key, row in pairs.items():
        row["attempts"] = 4
        row["pairs"] = 1
        row["all_correct"] = int(row["verified"] == 4)
        row["whole_pair"] = int(row["preserved"] == 2 and row["repaired"] == 2)
        families[ids[key]].update(row)
        total.update(row)
    return {
        "trace": digest(path),
        "totals": dict(total),
        "families": {str(k): dict(v) for k, v in families.items()},
        "pairs": dict(pairs),
    }


def evaluate(out, weights):
    if weights and digest(weights / "adapter_model.safetensors") != (weights / "weights.sha256").read_text().strip():
        raise ValueError("Changed adapter")
    out.mkdir(parents=True)
    tok, model = load_base()
    choose = decoder(tok, model, str(weights) if weights else None)
    for condition in CONDITIONS:
        path = out / (condition + ".jsonl")
        rollout(path, choose, states=sessions("test", condition), batch_size=32)
        result = score(path, condition)
        save(path.with_suffix(".json"), result)
        sys.stdout.write(condition + " " + json.dumps(result["totals"]) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("prepare", "fit", "evaluate", "verify"):
        cmd = sub.add_parser(name)
        cmd.add_argument("out", type=Path)
        if name == "fit":
            cmd.add_argument("arm", choices=ARMS)
            cmd.add_argument("seed", type=int, choices=SEEDS)
        if name == "evaluate":
            cmd.add_argument("--weights", type=Path)
    args = parser.parse_args()
    if args.action == "prepare":
        balance(args.out, ARMS, lessons)
    elif args.action == "fit":
        fit(args.out, args.arm, args.seed)
    elif args.action == "evaluate":
        evaluate(args.out, args.weights)
    else:
        for condition in CONDITIONS:
            path = args.out / (condition + ".jsonl")
            result = score(path, condition)
            if result != json.loads(path.with_suffix(".json").read_text()):
                raise ValueError("Score mismatch")
            sys.stdout.write(condition + " " + json.dumps(result["totals"]) + "\n")
