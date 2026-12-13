"""One inference-only job after all weights are frozen."""

import subprocess
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-clarify-transfer")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=4500,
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
    try:
        subprocess.run(
            [
                "python3",
                "-u",
                "-m",
                "competition.glimmer_repair.effort.audit.policy_sql.clarify.transfer.predict",
                "/results",
            ],
            cwd=root,
            check=True,
        )
    finally:
        volume.commit()
