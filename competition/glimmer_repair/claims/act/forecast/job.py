"""Bound the private run and persist partial results if it is interrupted."""

import os
import subprocess
import tarfile
import time
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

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
def run(tag: str, first: str = "", pilot_budget: int = 0, replicate: bool = False):
    start = time.monotonic()
    if not tag.isalnum():
        raise ValueError("Invalid tag")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as source:
        source.extractall(root, filter="data")
    out = Path("/results") / tag
    module = "competition.glimmer_repair.claims.act.forecast."
    if first and not first.isalnum():
        raise ValueError("Invalid study")
    args = [module + "follow", out, Path("/results") / first] if first else [module + "run", out]
    if replicate:
        args = [module + "repeat", "run", out, "--pilot", Path("/results") / first / "pilot"]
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

    if first and pilot_budget:
        remaining = pilot_budget - (time.monotonic() - start)
        if remaining >= 350:
            subprocess.run(["python3", "-u", "-m", module + "executable", "run", out / "pilot"], cwd=root, check=True)
            volume.commit()
        else:
            (out / "pilot-skipped.txt").write_text(f"{remaining:.1f} seconds remaining")
            volume.commit()
