"""Direct-only diagnostic on the saved adapter and original model."""

import os
import subprocess
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-claim-controls")
if modal.is_local():
    image = image.add_local_file(os.environ["CLAIM_PROMPTS"], "/input/questions.jsonl")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=1200,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str):
    if not tag.isalnum():
        raise ValueError(tag)
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    for name, weights in [("trained", ["/results/claims-trained"]), ("base", [])]:
        out = Path("/results") / ("claims-" + tag + name)
        out.mkdir()
        subprocess.run(
            [
                "python3",
                "-u",
                "-m",
                "competition.glimmer_repair.effort.audit.prompt_check.channel.confirm.predict",
                "/input/questions.jsonl",
                out / "answers.jsonl",
                "1024",
                *weights,
            ],
            cwd=root,
            check=True,
        )
        volume.commit()
