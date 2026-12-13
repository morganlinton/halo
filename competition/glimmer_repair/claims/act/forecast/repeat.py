"""Replicate the executable pilot and evaluate all three seeds on scope without retraining on it."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from ..evidence.run import digest, train
from ..run import decoder, load_base, rollout
from . import executable, scope
from .audit import read
from .follow_score import scope_counts
from .score import report
from .tasks import ROOT, SEEDS


def scope_sessions():
    return {k: executable.Program(e.case) for k, e in scope.sessions().items()}


def run(out, pilot):
    from peft import PeftModel  # noqa: PLC0415

    out.mkdir(parents=True)
    subprocess.run([sys.executable, "-m", __package__ + ".executable", "prepare", out], check=True)
    if read(out / "training.json") != read(pilot / "training.json"):
        raise ValueError("Pilot curriculum changed")
    for seed in SEEDS[1:]:
        train(out, out, "program", seed, expected_steps=10)
        sys.stdout.write(f"trained {seed}\n")
        sys.stdout.flush()
    tok, model = load_base()
    for seed in (*SEEDS[1:], SEEDS[0]):
        name = f"program-{seed}"
        weights = (pilot if seed == SEEDS[0] else out) / name
        if digest(weights / "adapter_model.safetensors") != (weights / "weights.sha256").read_text().strip():
            raise ValueError("Adapter changed")
        if isinstance(model, PeftModel):
            model.load_adapter(str(weights), adapter_name=name)
        else:
            model = PeftModel.from_pretrained(model, str(weights), adapter_name=name)
        if seed != SEEDS[0]:
            model.set_adapter(name)
            predict(out / name, tok, model, executable.sessions(), 16)
    for seed in SEEDS:
        name = f"program-{seed}"
        model.set_adapter(name)
        predict(out / ("scope-" + name), tok, model, scope_sessions(), 24)


def predict(prefix, tok, model, states, batch):
    path = prefix.with_suffix(".jsonl")
    rollout(path, decoder(tok, model, None), states=states, batch_size=batch)
    path.with_suffix(".complete").write_text(digest(path) + "\n")
    sys.stdout.write(f"{path.name} complete\n")
    sys.stdout.flush()


def score(root, record):
    for seed in SEEDS[1:]:
        executable.score(root, record, seed)
    for seed in SEEDS:
        p = root / f"scope-program-{seed}.jsonl"
        if digest(p) != p.with_suffix(".complete").read_text().strip():
            raise ValueError("Changed scope trace")
        r = report(p, factory=scope_sessions)
        r["scope"] = scope_counts(p, r["records"], scope_sessions)
        dest = p.with_suffix(".json")
        if record and not dest.exists():
            dest.write_text(json.dumps(r, sort_keys=True, indent=2) + "\n")
        if read(dest) != r:
            raise ValueError("Changed scope scores")
        sys.stdout.write(json.dumps(r["totals"]) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("run", "score"))
    parser.add_argument("root", type=Path, nargs="?", default=ROOT / "repeat")
    parser.add_argument("--pilot", type=Path)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    if args.command == "run":
        if not args.pilot:
            parser.error("--pilot is required for training")
        run(args.root, args.pilot)
    else:
        score(args.root, args.record)
