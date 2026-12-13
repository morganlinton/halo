"""Run the fixed two-file comparison on one H200, loading the base once."""

import hashlib
import subprocess
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-command-repair")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=690,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str, trained: str):
    if not tag.isalnum() or not trained.isalnum():
        raise ValueError("Use alphanumeric names")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    out = Path("/results") / tag
    out.mkdir()
    adapter = Path("/results") / trained
    expected = (root / "competition/glimmer_repair/claims/act/results/weights.sha256").read_text().strip()
    with (adapter / "adapter_model.safetensors").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError("Wrong pilot adapter")
    subprocess.run(
        ["python3", "-u", "-m", "competition.glimmer_repair.claims.act.transfer", str(out), str(adapter)],
        cwd=root,
        check=True,
    )
    volume.commit()
