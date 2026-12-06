"""Bound the private run and persist partial results if it is interrupted."""

import subprocess
import tarfile
from pathlib import Path

import modal

from competition.metric_twins.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-predict-before-probing")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=2220,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str):
    if not tag.isalnum():
        raise ValueError("Invalid tag")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as source:
        source.extractall(root, filter="data")
    out = Path("/results") / tag
    with subprocess.Popen(
        ["python3", "-u", "-m", "competition.metric_twins.claims.act.forecast.run", out], cwd=root
    ) as proc:
        while True:
            try:
                status = proc.wait(timeout=60)
            except subprocess.TimeoutExpired:
                volume.commit()
                continue
            volume.commit()
            if status:
                raise RuntimeError(f"Study exited with status {status}")
            break
