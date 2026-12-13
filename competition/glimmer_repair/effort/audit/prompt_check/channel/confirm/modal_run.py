"""Private inference on prompt-only input using the same pinned image."""

import hashlib
import os
import subprocess
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-routing-confirm")
if modal.is_local():
    image = image.add_local_file(os.environ["CHECK_QUESTIONS"], "/input/questions.jsonl")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=8400,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def compare():
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    adapter = Path("/results/selected")
    out = Path("/results/routing-confirm-v1")
    out.mkdir()
    with (adapter / "adapter_model.safetensors").open("rb") as stream:
        (out / "weights.txt").write_text(hashlib.file_digest(stream, "sha256").hexdigest() + "\n")
    for name in ("base", "selected", "long"):
        subprocess.run(
            [
                "python3",
                "-u",
                "-m",
                "competition.glimmer_repair.effort.audit.prompt_check.channel.confirm.predict",
                "/input/questions.jsonl",
                out / (name + ".jsonl"),
                "8192" if name == "long" else "1024",
                *([adapter] if name == "selected" else []),
            ],
            cwd=root,
            check=True,
        )
        volume.commit()
