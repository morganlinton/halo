"""Private one-GPU worker. Training archives exclude final questions and raw teacher exports."""

import os
import subprocess
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-scaled-repairs")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=int(os.environ.get("SCALE_TIMEOUT", "5400")),
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str, arm: str, seed: int, mode: str = "fit", passes: int = 1):
    if not tag.isalnum() or mode not in ("fit", "final", "hidden", "dev"):
        raise ValueError("Invalid job")
    src = Path("/tmp/source")
    src.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(src, filter="data")
    out = Path("/results") / tag
    module = "competition.glimmer_repair.claims.act.forecast.scale.run"

    def call(*args):
        with subprocess.Popen(["python3", "-u", "-m", module, *args], cwd=src) as proc:
            while True:
                try:
                    code = proc.wait(timeout=60)
                    break
                except subprocess.TimeoutExpired:
                    volume.commit()
            if code:
                raise subprocess.CalledProcessError(code, proc.args)

    try:
        if mode == "fit":
            call("fit", out, arm, str(seed), "--passes", str(passes))
            volume.commit()
        weights = [] if arm == "base" else ["--weights", out / f"{arm}-{seed}"]
        dest = "dev" if mode == "fit" else mode
        call(
            "evaluate",
            out / dest,
            "final" if mode == "final" else "dev",
            *weights,
            *(["--hidden"] if mode == "hidden" else []),
        )
    finally:
        volume.commit()
