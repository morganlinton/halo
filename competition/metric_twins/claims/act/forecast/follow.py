"""Add a matched direct control and separate knowing an example from implementing the rule."""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

from ..evidence.run import digest, train
from ..run import decoder, load_base, rollout
from . import scope
from .tasks import ARMS, ROOT, SEEDS, sessions

ALL = ("direct", *ARMS)


def run(out, first, fresh=False):
    from peft import PeftModel  # noqa: PLC0415

    start = time.monotonic()
    out.mkdir(parents=True)

    def save(name):
        with (out / "elapsed.tsv").open("a") as f:
            f.write(f"{name}\t{time.monotonic() - start:.3f}\n")
        sys.stdout.write(name + " complete\n")
        sys.stdout.flush()

    practice = out / "practice"
    subprocess.run([sys.executable, "-m", __package__ + ".practice", practice, "--direct"], check=True)
    info = json.loads((practice / "training.json").read_text())
    if any(info[a] != json.loads((first / "training.json").read_text())[a] for a in ARMS):
        raise ValueError("Earlier practice changed")
    (out / "training.json").write_text(json.dumps(info, indent=2) + "\n")
    save("practice")
    for seed in SEEDS:
        train(out, practice, "direct", seed, expected_steps=10)
        save(f"direct-{seed}-trained")
    tok, model = load_base()

    def predict(name, states):
        path = out / (name + ".jsonl")
        rollout(path, decoder(tok, model, None), states=states, batch_size=24 if name.startswith("scope-") else 16)
        path.with_suffix(".complete").write_text(digest(path) + "\n")
        save(name)

    predict("scope-base", scope.sessions())
    for arm in ALL:
        for seed in SEEDS:
            name = f"{arm}-{seed}"
            weights = (out if arm == "direct" else first) / name
            reference = weights if fresh or arm == "direct" else ROOT / "results" / name
            if digest(weights / "adapter_model.safetensors") != (reference / "weights.sha256").read_text().strip():
                raise ValueError("Wrong checkpoint")
            if isinstance(model, PeftModel):
                model.load_adapter(str(weights), adapter_name=name)
            else:
                model = PeftModel.from_pretrained(model, str(weights), adapter_name=name)
            model.set_adapter(name)
            if arm == "direct":
                predict(name, sessions())
            predict("scope-" + name, scope.sessions())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("first", type=Path)
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args()
    run(args.out, args.first, args.fresh)
