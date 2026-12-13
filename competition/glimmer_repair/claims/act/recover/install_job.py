"""Bounded follow-up using the frozen checkpoints on the installation twins."""

import os
import subprocess
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-installed-twins")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=int(os.environ["INSTALL_TIMEOUT"]),
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(
    tag: str,
    previous: str,
    study: str,
    extra: bool = False,
    feedback_seeds: int = 0,
    reuse: str = "",
    predict: bool = False,
):
    if not all(s.isalnum() for s in (tag, previous, study)):
        raise ValueError("Use alphanumeric names")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    volume_root = Path("/results")
    out = volume_root / tag
    out.mkdir()
    if reuse and (not reuse.isalnum() or feedback_seeds):
        raise ValueError("Invalid reuse request")
    if predict:
        if not reuse:
            raise ValueError("Supply trained runtime adapters")
        subprocess.run(
            [
                "python3",
                "-u",
                "-m",
                "competition.glimmer_repair.claims.act.recover.expectation",
                "--generate",
                out,
                volume_root / reuse,
            ],
            cwd=root,
            check=True,
        )
        volume.commit()
        return
    if feedback_seeds:
        if feedback_seeds not in (1, 2, 3):
            raise ValueError("Use one to three seeds")
        subprocess.run(
            [
                "python3",
                "-u",
                "-m",
                "competition.glimmer_repair.claims.act.recover.feedback_train",
                out,
                *["41", "73", "107"][:feedback_seeds],
            ],
            cwd=root,
            check=True,
        )
        volume.commit()
    subprocess.run(
        [
            "python3",
            "-u",
            "-m",
            "competition.glimmer_repair.claims.act.recover.install_run",
            out,
            volume_root / previous,
            volume_root / study,
            *(["--reuse", volume_root / reuse] if reuse else []),
            "--feedback-seeds",
            str(feedback_seeds),
            *(["--extra"] if extra else []),
        ],
        cwd=root,
        check=True,
    )
    volume.commit()
