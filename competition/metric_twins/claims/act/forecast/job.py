"""Bound the private run and persist partial results if it is interrupted."""

import os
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
    timeout=int(os.environ.get("FORECAST_TIMEOUT", "2220")),
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str, first: str = ""):
    if not tag.isalnum():
        raise ValueError("Invalid tag")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as source:
        source.extractall(root, filter="data")
    out = Path("/results") / tag
    module = "competition.metric_twins.claims.act.forecast."
    if first and not first.isalnum():
        raise ValueError("Invalid study")
    args = [module + "follow", out, Path("/results") / first] if first else [module + "run", out]
    with subprocess.Popen(["python3", "-u", "-m", *args], cwd=root) as proc:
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
