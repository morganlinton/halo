"""Train on probe outages and replay every action under three availability conditions."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from ...evidence.run import digest, train
from ...run import decoder, load_base, rollout
from ..scale.run import save
from ..scale.teacher import balance
from .world import ARMS, ROOT, SEEDS, lessons, sessions


def fit(out, arm, seed):
    stats = balance(out, ARMS, lessons)
    if stats != json.loads((ROOT / "training.json").read_text()):
        raise ValueError("Changed practice")
    train(out, out, arm, seed, expected_steps=stats[arm]["rows"] // 18)


def score(path):
    states = sessions()
    for line in path.read_text().splitlines():
        row = json.loads(line)
        e = states[row["id"]]
        e.step(row["action"])
        if e.history[-1][1] != row["feedback"]:
            raise ValueError("Feedback mismatch")
    totals = defaultdict(Counter)
    pairs = defaultdict(Counter)
    for key, e in states.items():
        result = e.score()
        totals[e.mode].update(result)
        totals[e.mode]["attempts"] += 1
        pairs[key.split("/")[0]].update(result)
    return {
        "trace": digest(path),
        "totals": dict(totals),
        "pairs": dict(pairs),
        "whole_pair": sum(r["success"] == 24 for r in pairs.values()),
    }


def evaluate(out, weights):
    if weights and digest(weights / "adapter_model.safetensors") != (weights / "weights.sha256").read_text().strip():
        raise ValueError("Changed adapter")
    out.mkdir(parents=True)
    path = out / "actions.jsonl"
    rollout(path, decoder(*load_base(), str(weights) if weights else None), states=sessions(), batch_size=32)
    save(out / "scores.json", score(path))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for name in ("fit", "evaluate", "verify"):
        cmd = commands.add_parser(name)
        cmd.add_argument("out", type=Path)
        if name == "fit":
            cmd.add_argument("arm", choices=ARMS)
            cmd.add_argument("seed", type=int, choices=SEEDS)
        if name == "evaluate":
            cmd.add_argument("--weights", type=Path)
    args = parser.parse_args()
    if args.action == "fit":
        fit(args.out, args.arm, args.seed)
    elif args.action == "evaluate":
        evaluate(args.out, args.weights)
    else:
        result = score(args.out / "actions.jsonl")
        if result != json.loads((args.out / "scores.json").read_text()):
            raise ValueError("Changed scores")
        sys.stdout.write(json.dumps(result["totals"]) + "\n")
