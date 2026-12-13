"""Run the frozen comparison in a private volume using a git archive supplied as CELL_SOURCE."""

import subprocess
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-ci-policy")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=3600,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str):
    if not tag.isalnum():
        raise ValueError("Use a fresh alphanumeric name")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    out = Path("/results") / tag
    if out.exists():
        raise FileExistsError(out)
    module = "competition.glimmer_repair.claims.act.forecast.ci.run"
    try:
        with subprocess.Popen(["python3", "-u", "-m", module, "run", out], cwd=root) as process:
            while True:
                try:
                    code = process.wait(timeout=60)
                    break
                except subprocess.TimeoutExpired:
                    volume.commit()
            if code:
                raise subprocess.CalledProcessError(code, process.args)
    finally:
        volume.commit()
