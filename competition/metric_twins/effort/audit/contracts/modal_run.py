"""Use the pinned Halo image and private volume from the one-cell study."""

import sys
import tarfile
from pathlib import Path

import modal

from competition.metric_twins.effort.audit.cell.modal_run import image, volume
from competition.metric_twins.effort.audit.contracts.data import ARMS

app = modal.App("halo-metric-contracts")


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
def compare(seed: int):
    if seed not in (41, 42, 43):
        raise ValueError(seed)
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    sys.path.insert(0, str(root))
    from competition.metric_twins.effort.audit.contracts.runtime import train_compare  # noqa: PLC0415

    return train_compare(root, volume, seed, "contracts-v1", "effort.audit.contracts.data", ARMS, {})
