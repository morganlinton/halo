"""Reload three private checkpoints and compare them with original direct Glimmer."""

import hashlib
import subprocess
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-finish-general")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=1500,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str, first: str, varied: str):
    if not all(s.isalnum() for s in (tag, first, varied)):
        raise ValueError("Use alphanumeric run names")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    out = Path("/results") / tag
    out.mkdir()
    code = "from competition.glimmer_repair.effort.audit.prompt_check.channel.predict import main; import sys; main('questions.jsonl',sys.argv[1],sys.argv[2] or None,32,direct_only=True)"
    for name, source in [
        ("base", ""),
        ("varied", varied + "/evidence"),
        ("evidence", first + "/evidence"),
        ("decision", first + "/decision"),
    ]:
        weights = ""
        if source:
            folder = Path("/results") / source
            with (folder / "adapter_model.safetensors").open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != (folder / "weights.txt").read_text().strip():
                    raise ValueError("Wrong checkpoint")
            weights = str(folder)
        subprocess.run(["python3", "-u", "-c", code, out / (name + ".jsonl"), weights], cwd=root, check=True)
        volume.commit()
