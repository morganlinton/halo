"""One private development pilot with a shared model cache and no retries."""

import hashlib
import json
import shutil
import subprocess
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-finish-the-code")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=1260,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str):
    if not tag.isalnum():
        raise ValueError("Use a fresh alphanumeric tag")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    out = Path("/results") / tag
    out.mkdir()
    module = "competition.glimmer_repair.claims.act"

    def call(*args):
        subprocess.run(["python3", "-u", "-m", *args], cwd=root, check=True)

    call(module + ".practice", root / "practice")
    source = root / "practice/vanilla.jsonl"
    (out / "practice.sha256").write_text(hashlib.sha256(source.read_bytes()).hexdigest() + "\n")
    call(module + ".run", out / "base.jsonl", "--generate")
    volume.commit()
    trained = root / "trained"
    call("competition.glimmer_repair.muse.train", "vanilla", "41", root / "practice", trained)
    (checkpoint,) = trained.glob("checkpoint-*")
    for name in ("adapter_config.json", "adapter_model.safetensors", "trainer_state.json"):
        shutil.copyfile(checkpoint / name, out / name)
    shutil.copyfile(trained.with_suffix(".yaml"), out / "config.yaml")
    if json.loads((out / "trainer_state.json").read_text())["global_step"] != 11:
        raise ValueError("Unexpected training length")
    with (out / "adapter_model.safetensors").open("rb") as f:
        (out / "weights.sha256").write_text(hashlib.file_digest(f, "sha256").hexdigest() + "\n")
    volume.commit()
    call(module + ".run", out / "trained.jsonl", "--generate", "--adapter", out)
    volume.commit()
