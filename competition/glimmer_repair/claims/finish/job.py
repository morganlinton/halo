"""One private matched training and evaluation run."""

import hashlib
import os
import shutil
import subprocess
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-finish-claims")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=int(os.environ.get("FINISH_TIMEOUT", "4500")),
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str, adapters: str = "", varied: bool = False):
    if varied and not adapters:
        raise ValueError("Supply the earlier comparison adapter")
    if not tag.isalnum() or (adapters and not adapters.isalnum()):
        raise ValueError(tag)
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    out = Path("/results") / tag
    out.mkdir()
    prefix = "competition.glimmer_repair."
    predictor = prefix + "effort.audit.prompt_check.channel.predict"

    def call(*args):
        subprocess.run(["python3", "-u", *args], cwd=root, check=True)

    def predict(order, name, weights="", reason=False, source=None):
        dest = out / order / (name + ".jsonl")
        code = f"from {predictor} import main; import sys; main(sys.argv[1],sys.argv[2],sys.argv[3] or None,1024,direct_only={not reason})"
        try:
            call("-c", code, source or root / "input" / order / "questions.jsonl", dest, weights)
        finally:
            volume.commit()

    for order in ("evidence",) if varied else ("decision", "evidence"):
        dest = out / order
        dest.mkdir()
        data = root / "input" / order
        if adapters:
            saved = Path("/results") / adapters / order
            with (saved / "adapter_model.safetensors").open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != (saved / "weights.txt").read_text().strip():
                    raise ValueError("Adapter digest mismatch")
            if varied:
                predict(order, "previous", saved)
            else:
                other = "decision" if order == "evidence" else "evidence"
                cross = root / "input" / other / "cross.jsonl"
                if cross.exists():
                    predict(order, "cross", saved, source=cross)
                predict(order, "trained", saved)
                predict(order, "base")
                continue
        call("-m", prefix + "claims.validate", data / "vanilla.jsonl", dest / "training.json")
        trained = Path("/tmp") / order
        call("-m", prefix + "muse.train", "vanilla", "41", data, trained)
        (checkpoint,) = trained.glob("checkpoint-*")
        for name in ("adapter_config.json", "adapter_model.safetensors", "trainer_state.json"):
            shutil.copyfile(checkpoint / name, dest / name)
        shutil.copyfile(trained.with_suffix(".yaml"), dest / "config.yaml")
        with (dest / "adapter_model.safetensors").open("rb") as f:
            (dest / "weights.txt").write_text(hashlib.file_digest(f, "sha256").hexdigest() + "\n")
        volume.commit()
        predict(order, "trained", dest)
        predict(order, "base")
    predict("evidence", "reason", reason=True)
