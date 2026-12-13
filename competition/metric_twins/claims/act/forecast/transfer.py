"""Train one matched pair or independently replay all three pairs."""

import argparse
import json
import sys
from pathlib import Path

from ..evidence.run import digest, train
from ..run import decoder, load_base, rollout
from . import adapt
from .audit import read, replay
from .certify import inspect_case
from .score import grade
from .tasks import ROOT, SEEDS


def score(path):
    states = replay(path, adapt.held_out)
    rows = {}
    for k, e in states.items():
        grade_row = grade(e, True)
        exact = inspect_case(e.case)["status"]
        rows[k] = {
            "verified": grade_row["verified"] and exact == "equivalent",
            "false_stop": e.done and exact == "different",
            "unresolved": exact == "unsupported",
            "timeout": not e.done,
        }
    totals = {key: sum(row[key] for row in rows.values()) for key in next(iter(rows.values()))}
    # Same installation, changed request. Both tools require a different fix when swapped.
    totals["all_four"] = sum(
        all(rows[f"transfer/{t}{target}-{pair}"]["verified"] for target in ("-", t * 2) for pair in ("56", "65"))
        for t in "[]{}()"
    )
    return {"totals": totals, "records": rows, "trace_sha256": digest(path)}


def run(root, seed):
    from peft import PeftModel  # noqa: PLC0415

    if adapt.measure(root, adapt.ARMS) != read(ROOT / "transfer-practice.json"):
        raise ValueError("Practice changed")
    out = root / str(seed)
    out.mkdir()
    order = adapt.ARMS if SEEDS.index(seed) % 2 == 0 else adapt.ARMS[::-1]
    for arm in order:
        train(out, root, arm, seed, expected_steps=10)
    tok, model = load_base()
    for arm in ("base", *adapt.ARMS):
        if arm != "base":
            path = str(out / f"{arm}-{seed}")
            if isinstance(model, PeftModel):
                model.load_adapter(path, adapter_name=arm)
            else:
                model = PeftModel.from_pretrained(model, path, adapter_name=arm)
            model.set_adapter(arm)
        path = out / (arm + ".jsonl")
        rollout(path, decoder(tok, model, None), states=adapt.held_out(), batch_size=16)
        path.with_suffix(".json").write_text(json.dumps(score(path), indent=2) + "\n")


def decision(rows):
    gains = [r["varied"]["all_four"] - r["ordinary"]["all_four"] for r in rows.values()]
    delta = sum(r["varied"]["false_stop"] - r["ordinary"]["false_stop"] for r in rows.values())
    unresolved = sum(r[a]["unresolved"] for r in rows.values() for a in adapt.ARMS)
    if len(gains) != len(SEEDS):
        raise ValueError("Missing paired seeds")
    return {
        "group_gains": gains,
        "false_stop_change": delta,
        "unresolved": unresolved,
        "passed": sum(v > 0 for v in gains) >= 2 and sum(gains) > 0 and delta <= 0 and unresolved == 0,
    }


def verify(root):
    rows = {}
    for seed in SEEDS:
        rows[seed] = {}
        for arm in ("base", *adapt.ARMS):
            path = root / str(seed) / (arm + ".jsonl")
            result = score(path)
            if result != read(path.with_suffix(".json")):
                raise ValueError(f"Replay mismatch for {arm} at {seed}")
            rows[seed][arm] = result["totals"]
    return {"per_seed": rows, "decision": decision(rows)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path)
    parser.add_argument("--verify", type=Path)
    parser.add_argument("--seed", type=int, choices=SEEDS)
    args = parser.parse_args()
    if args.verify is not None and args.train is None and args.seed is None:
        sys.stdout.write(json.dumps(verify(args.verify), indent=2) + "\n")
    elif args.train is not None and args.seed is not None and args.verify is None:
        run(args.train, args.seed)
    else:
        parser.error("Supply --train and --seed together or --verify alone")
