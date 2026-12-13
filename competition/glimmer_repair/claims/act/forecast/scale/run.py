"""Train one pinned Halo adapter or score a frozen checkpoint. Only explicit evaluation reads a quiz."""

import argparse
import json
import os
import random
import sys
from collections import Counter
from pathlib import Path

from ...evidence.run import digest, train
from ...run import decoder, load_base, rollout
from ..audit import read
from .teacher import lessons, write
from .world import ARMS, ROOT, SEEDS, grade, sessions


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2)
        stream.write("\n")


def prepare(out, arm, seed, passes):
    out.mkdir(parents=True)
    folder = out / arm
    folder.mkdir()
    rows = lessons(arm)
    expected = read(ROOT / "training.json")[arm]
    order = list(range(len(rows)))
    rng = random.Random(97)
    extras = order.copy()
    rng.shuffle(extras)
    while len(order) < expected["rows"]:
        order.append(extras.pop())
    rng.shuffle(order)
    path = folder / "vanilla.jsonl"
    write(path, [rows[i] for i in order])
    if digest(path) != expected["sha256"]:
        raise ValueError("Training data changed")
    if passes == 2:
        second = order.copy()
        random.Random(seed).shuffle(second)
        write(path, [rows[i] for i in order + second])
    save(
        out / "fit.json",
        {
            "arm": arm,
            "seed": seed,
            "passes": passes,
            "sha256": digest(path),
            "rows": len(order) * passes,
            "tokens": expected["tokens"] * passes,
        },
    )
    return len(order) * passes


def fit(out, arm, seed, passes):
    rows = prepare(out, arm, seed, passes)
    train(out, out, arm, seed, expected_steps=rows // 18)


def score(path, split, hidden=False):
    states = sessions(split, hidden)
    for line in path.read_text().splitlines():
        row = json.loads(line)
        e = states[row["id"]]
        e.step(row["action"])
        if e.history[-1][1] != row["feedback"]:
            raise ValueError("Replay mismatch")
    records = {k: grade(e) for k, e in states.items()}
    totals = Counter()
    pairs = {}
    for k, r in records.items():
        key, side, install = k.split("/")
        row = pairs.setdefault(key, Counter())
        for field, value in r.items():
            if field != "witnesses":
                row[field] += int(value)
        if side == "0":
            other = records[f"{key}/1/{install}"]
            row["both_requests"] += int(r["verified"] and other["verified"])
            if install == "00":
                row["same_helpers"] += int(r["verified"] and other["verified"])
    for row in pairs.values():
        row["whole_pair"] = int(row["verified"] == 8)
        totals.update(row)
    totals.update({"attempts": len(states), "pairs": len(pairs)})
    return {"trace": digest(path), "totals": dict(totals), "pairs": pairs, "records": records}


def check_adapter(weights, reference=None):
    expected = (weights / "weights.sha256").read_text().strip()
    if reference:
        if expected != (reference / "weights.sha256").read_text().strip():
            raise ValueError("Wrong adapter or order")
        if (weights / "adapter_config.json").read_bytes() != (reference / "adapter_config.json").read_bytes():
            raise ValueError("Adapter config mismatch")
    if digest(weights / "adapter_model.safetensors") != expected:
        raise ValueError("Adapter digest mismatch")
    return expected


def evaluate(out, split, weights, hidden, seed=41, selected=False):
    reference = ROOT / "results/plan1-503" if selected else None
    adapter = check_adapter(weights, reference) if weights else None
    out.mkdir(parents=True)
    tok, model = load_base(seed)
    path = out / "actions.jsonl"
    rollout(
        path, decoder(tok, model, str(weights) if weights else None), states=sessions(split, hidden), batch_size=24
    )
    result = score(path, split, hidden)
    save(
        out / "evaluation.json",
        {"seed": seed, "adapter_sha256": adapter, "trace": result["trace"], "split": split, "hidden": hidden},
    )
    save(out / "scores.json", result)
    sys.stderr.write(f"Evaluation seed {seed}. Scores in {out}\n")
    sys.stdout.write(json.dumps(result["totals"]) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("fit", "prepare"):
        train_cmd = commands.add_parser(action)
        train_cmd.add_argument("out", type=Path)
        train_cmd.add_argument("arm", choices=ARMS)
        train_cmd.add_argument("seed", type=int, choices=SEEDS)
        train_cmd.add_argument("--passes", type=int, choices=(1, 2), default=1)
    for name in ("evaluate", "verify"):
        cmd = commands.add_parser(name)
        cmd.add_argument("out", type=Path)
        cmd.add_argument("split", choices=("dev", "final"))
        cmd.add_argument("--hidden", action="store_true")
        if name == "evaluate":
            cmd.add_argument("--weights", type=Path)
            cmd.add_argument("--seed", type=int, default=os.environ.get("GLIMMER_REPAIR_SEED", "41"))
            cmd.add_argument("--selected", action="store_true", help="Check supplied weights against writer 503")
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.out, args.arm, args.seed, args.passes)
    elif args.action == "fit":
        fit(args.out, args.arm, args.seed, args.passes)
    elif args.action == "evaluate":
        evaluate(args.out, args.split, args.weights, args.hidden, args.seed, args.selected)
    else:
        result = score(args.out / "actions.jsonl", args.split, args.hidden)
        if result != read(args.out / "scores.json"):
            raise ValueError("Score mismatch")
        sys.stdout.write(json.dumps(result["totals"]) + "\n")
