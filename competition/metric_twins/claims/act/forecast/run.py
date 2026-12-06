"""One reproducible paired experiment in the pinned Halo image."""

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

from ..evidence.run import digest, train
from ..run import decoder, load_base, rollout
from .tasks import ARMS, SEEDS, sessions

ORDER = [(arm, seed) for i, seed in enumerate(SEEDS) for arm in (ARMS if i % 2 == 0 else reversed(ARMS))]


def evaluate(out, save):
    from peft import PeftModel  # noqa: PLC0415

    tok, model = load_base()
    for name in [*(f"{a}-{s}" for a, s in ORDER), "base"]:
        if name != "base":
            weights = out / name
            if digest(weights / "adapter_model.safetensors") != (weights / "weights.sha256").read_text().strip():
                raise ValueError("Adapter changed")
            if isinstance(model, PeftModel):
                model.load_adapter(str(weights), adapter_name=name)
            else:
                model = PeftModel.from_pretrained(model, str(weights), adapter_name=name)
            model.set_adapter(name)
        path = out / (name + ".jsonl")
        if name == "base":
            with model.disable_adapter():
                rollout(path, decoder(tok, model, None), states=sessions(), batch_size=16)
        else:
            rollout(path, decoder(tok, model, None), states=sessions(), batch_size=16)
        path.with_suffix(".complete").write_text(digest(path) + "\n")
        save(name)


def run(out):
    start = time.monotonic()
    out.mkdir(parents=True)

    def save(name):
        with (out / "elapsed.tsv").open("a") as f:
            f.write(f"{name}\t{time.monotonic() - start:.3f}\n")
        sys.stdout.write(name + " complete\n")
        sys.stdout.flush()

    practice = out / "practice"
    subprocess.run([sys.executable, "-m", __package__ + ".practice", practice], check=True)
    shutil.copyfile(practice / "training.json", out / "training.json")
    save("practice")
    for arm, seed in ORDER:
        # Keep the training process isolated from the model used for evaluation.
        train(out, practice, arm, seed, expected_steps=10)
        save(f"{arm}-{seed}-trained")
    evaluate(out, save)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    run(parser.parse_args().out)
