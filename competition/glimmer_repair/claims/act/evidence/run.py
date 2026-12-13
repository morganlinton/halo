"""Run the same seven-action protocol for base and trained Glimmer."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from ..run import decoder, load_base, rollout
from .world import sessions


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def train(out, practice, arm, seed, expected_steps=20):
    dest = out / f"{arm}-{seed}"
    dest.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        trained = Path(tmp) / "adapter"
        subprocess.run(
            [
                sys.executable,
                "-m",
                "competition.glimmer_repair.muse.train",
                "vanilla",
                str(seed),
                practice / arm,
                trained,
            ],
            check=True,
        )
        (checkpoint,) = trained.glob("checkpoint-*")
        for file in ("adapter_config.json", "adapter_model.safetensors", "trainer_state.json"):
            shutil.copyfile(checkpoint / file, dest / file)
        shutil.copyfile(trained.with_suffix(".yaml"), dest / "config.yaml")
        state = json.loads((dest / "trainer_state.json").read_text())
        if state["global_step"] != expected_steps or state["epoch"] != 1:
            raise ValueError("Incomplete training")
        (dest / "weights.sha256").write_text(digest(dest / "adapter_model.safetensors") + "\n")


def predict(out, name, adapter, conditions):
    tok, model = load_base()
    choose = decoder(tok, model, adapter)
    for condition in conditions:
        states = sessions()
        for s in states.values():
            s.blind = condition == "blind"
            s.omit_expected = condition == "infer"
        path = out / (name + ("" if condition == "full" else "-" + condition) + ".jsonl")
        rollout(path, choose, states=states)
        path.with_suffix(".complete").write_text(digest(path) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("name")
    parser.add_argument("--adapter", type=Path)
    parser.add_argument("--conditions", nargs="+", choices=["full", "blind", "infer"], default=["full"])
    parser.add_argument("--train", type=Path)
    args = parser.parse_args()
    if args.train:
        arm, seed = args.name.split("-")
        train(args.out, args.train, arm, int(seed))
    else:
        predict(args.out, args.name, args.adapter, args.conditions)
