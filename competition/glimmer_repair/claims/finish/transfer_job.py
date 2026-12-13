"""Reload the fixed varied adapter and score it on archived and fresh requests."""

import hashlib
import subprocess
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-finish-transfer")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=1650,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str, varied: str):
    if not tag.isalnum() or not varied.isalnum():
        raise ValueError("Use alphanumeric run names")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    out = Path("/results") / tag
    out.mkdir()
    folder = Path("/results") / varied / "evidence"
    with (folder / "adapter_model.safetensors").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != (folder / "weights.txt").read_text().strip():
            raise ValueError("Wrong adapter")
    (root / "all.jsonl").write_bytes(
        b"".join((root / (name + ".jsonl")).read_bytes() for name in ("repair", "scope", "git"))
    )
    code = "from competition.glimmer_repair.effort.audit.prompt_check.channel.predict import main; import sys; main(sys.argv[1],sys.argv[2],sys.argv[3] or None,1024,direct_only=sys.argv[4]=='short')"
    for src, name, weight, mode in [
        ("all", "trained", folder, "short"),
        ("repair", "base", "", "short"),
        ("repair", "reason", "", "both"),
    ]:
        try:
            subprocess.run(
                ["python3", "-u", "-c", code, src + ".jsonl", out / (name + ".jsonl"), weight, mode],
                cwd=root,
                check=True,
            )
        finally:
            volume.commit()
