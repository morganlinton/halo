"""Run the retry comparison in the same pinned Halo image."""

import os
import sys
import tarfile
from pathlib import Path

import modal

from competition.metric_twins.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-retry-lab")
if modal.is_local():
    image = image.add_local_file(os.environ["ARC_PROMPTS"], "/input/arc.jsonl")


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
def compare(seed: int):
    if seed not in (41, 42, 43):
        raise ValueError(seed)
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    sys.path.insert(0, str(root))
    from competition.metric_twins.effort.audit.contracts.runtime import train_compare  # noqa: PLC0415
    from competition.metric_twins.effort.audit.retry_lab.data import ARMS  # noqa: PLC0415

    prior = {a + "-41": Path("/results/contracts-v1/41") / a for a in ("direct", "neutral", "contract")}
    return train_compare(root, volume, seed, "retry-v1", "effort.audit.retry_lab.data", ARMS, prior)
