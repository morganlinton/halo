"""One command for the matched CI experiment, or a local replay of every saved decision."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from ...evidence.run import train
from ...run import decoder, load_base, rollout
from ..audit import read
from .study import ARMS, ROOT, SEEDS, prepare, score, sessions


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def verify(root):
    if read(root / "training.json") != read(ROOT / "training.json"):
        raise ValueError("Training data changed")
    rows = {}
    for name in ["base", *(f"{a}-{s}" for s in SEEDS for a in ARMS)]:
        path = root / (name + ".jsonl")
        result = score(path)
        if read(path.with_suffix(".json")) != result:
            raise ValueError(f"Score mismatch {name}")
        rows[name] = result["totals"]

    def gains(key):
        return [rows[f"distinguish-{s}"]["fresh"][key] - rows[f"ordinary-{s}"]["fresh"][key] for s in SEEDS]

    delta = gains("recovered")
    passed = (
        sum(v > 0 for v in delta) >= 2
        and sum(delta) > 0
        and sum(gains("false_done")) <= 0
        and sum(gains("verified")) >= 0
        and sum(gains("preserved")) >= 0
    )
    return {"runs": rows, "recovery_gains": delta, "passed": passed}


def run(root):
    from peft import PeftModel  # noqa: PLC0415

    subprocess.run([sys.executable, "-m", __package__ + ".run", "prepare", str(root)], check=True)
    if read(root / "training.json") != read(ROOT / "training.json"):
        raise ValueError("Practice changed")
    names = []
    for i, seed in enumerate(SEEDS):
        for arm in ARMS if i % 2 == 0 else ARMS[::-1]:
            train(root, root, arm, seed, expected_steps=10)
            names.append(f"{arm}-{seed}")
            sys.stdout.write(names[-1] + " trained\n")
            sys.stdout.flush()
    tok, model = load_base()
    for name in ["base", *names]:
        if name != "base":
            if isinstance(model, PeftModel):
                model.load_adapter(str(root / name), adapter_name=name)
            else:
                model = PeftModel.from_pretrained(model, str(root / name), adapter_name=name)
            model.set_adapter(name)
        path = root / (name + ".jsonl")
        rollout(path, decoder(tok, model, None), states=sessions(), batch_size=16)
        result = score(path)
        save(path.with_suffix(".json"), result)
        sys.stdout.write(name + " " + json.dumps(result["totals"]) + "\n")
        sys.stdout.flush()
    save(root / "summary.json", verify(root))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "prepare", "verify"))
    parser.add_argument("root", type=Path, nargs="?", default=ROOT / "results")
    args = parser.parse_args()
    if args.action == "verify":
        result = verify(args.root)
        if result != read(args.root / "summary.json"):
            raise ValueError("Summary differs")
        sys.stdout.write(json.dumps(result, indent=2) + "\n")
    elif args.action == "prepare":
        prepare(args.root)
    else:
        run(args.root)
