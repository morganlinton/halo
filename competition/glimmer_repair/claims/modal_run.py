"""Private Glimmer comparison. Only the questions enter inference."""

import os
import shutil
import subprocess
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-claim-audit")
if modal.is_local():
    image = image.add_local_file(os.environ["CLAIM_PROMPTS"], "/input/questions.jsonl")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=3900,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str, adapter: str = "", train_seed: int = 0, limit: int = 2048, include_base: bool = False):
    if not tag.isalnum() or (adapter and not adapter.isalnum()) or (adapter and train_seed):
        raise ValueError(tag)
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    out = Path("/results") / ("claims-" + tag)
    out.mkdir()

    def call(module, *args):
        subprocess.run(["python3", "-u", "-m", "competition.glimmer_repair." + module, *args], cwd=root, check=True)

    if train_seed:
        call("claims.validate", root / "lessons/vanilla.jsonl", out / "training.json")
        call("muse.train", "vanilla", str(train_seed), root / "lessons", "/tmp/trained")
        (checkpoint,) = Path("/tmp/trained").glob("checkpoint-*")
        for name in ("adapter_config.json", "adapter_model.safetensors", "trainer_state.json"):
            shutil.copyfile(checkpoint / name, out / name)
        shutil.copyfile("/tmp/trained.yaml", out / "config.yaml")
        volume.commit()
        adapter = tag
    if include_base:
        try:
            call("effort.audit.prompt_check.channel.predict", "/input/questions.jsonl", out / "base.jsonl", str(limit))
        finally:
            volume.commit()
    weights = [Path("/results") / ("claims-" + adapter)] if adapter else []
    try:
        call(
            "effort.audit.prompt_check.channel.predict",
            "/input/questions.jsonl",
            out / "answers.jsonl",
            str(limit),
            *weights,
        )
    finally:
        volume.commit()
