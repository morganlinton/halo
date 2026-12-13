"""Private inference on prompt-only input using the same pinned image."""

import hashlib
import os
import subprocess
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-channel-check")
if modal.is_local():
    image = image.add_local_file(os.environ["CHECK_QUESTIONS"], "/input/questions.jsonl")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=9000,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def compare(limit: int = 1024):
    if limit not in (1024, 8192):
        raise ValueError(limit)
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    adapter = Path("/results/selected")
    out = Path("/results/channel-check-v1" if limit == 1024 else "/results/channel-long-v1")
    out.mkdir()
    with (adapter / "adapter_model.safetensors").open("rb") as stream:
        (out / "weights.txt").write_text(hashlib.file_digest(stream, "sha256").hexdigest() + "\n")
    for name in ("base", "selected"):
        subprocess.run(
            [
                "python3",
                "-u",
                "-m",
                "competition.glimmer_repair.effort.audit.prompt_check.channel.predict",
                "/input/questions.jsonl",
                out / (name + ".jsonl"),
                str(limit),
                *([adapter] if name == "selected" else []),
            ],
            cwd=root,
            check=True,
        )
        volume.commit()
