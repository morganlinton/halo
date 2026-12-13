"""Prepare fresh supervised lessons and train each seed in a separate Halo process."""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from .feedback import prepare


def train(out, seeds):
    from .validate import main as validate  # noqa: PLC0415

    practice = Path("/tmp/feedback-practice")
    prepare(practice / "feedback")
    validate(practice, out / "training.json", ("feedback",))
    for seed in seeds:
        dest = out / f"feedback-{seed}"
        dest.mkdir()
        trained = Path("/tmp") / dest.name
        subprocess.run(
            [
                sys.executable,
                "-m",
                "competition.glimmer_repair.muse.train",
                "vanilla",
                str(seed),
                practice / "feedback",
                trained,
            ],
            check=True,
        )
        (checkpoint,) = trained.glob("checkpoint-*")
        for file in ("adapter_config.json", "adapter_model.safetensors", "trainer_state.json"):
            shutil.copyfile(checkpoint / file, dest / file)
        shutil.copyfile(trained.with_suffix(".yaml"), dest / "config.yaml")
        state = json.loads((dest / "trainer_state.json").read_text())
        if state["global_step"] != 12 or state["epoch"] != 1:
            raise ValueError("Incomplete training")
        with (dest / "adapter_model.safetensors").open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        (dest / "weights.sha256").write_text(digest + "\n")
        shutil.rmtree(trained)


if __name__ == "__main__":
    train(Path(sys.argv[1]), [int(x) for x in sys.argv[2:]])
