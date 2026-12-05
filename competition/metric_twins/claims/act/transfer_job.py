"""Run the fixed two-file comparison on one H200, loading the base once."""

import hashlib
import os
import sys
import tarfile
from pathlib import Path

import modal

from competition.metric_twins.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-command-repair")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=750,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str, trained: str):
    if not tag.isalnum() or not trained.isalnum():
        raise ValueError("Use alphanumeric names")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    os.chdir(root)
    sys.path.insert(0, str(root))
    from competition.metric_twins.claims.act.command import sessions  # noqa: PLC0415
    from competition.metric_twins.claims.act.guard import guarded  # noqa: PLC0415
    from competition.metric_twins.claims.act.run import decoder, load_base, rollout  # noqa: PLC0415

    out = Path("/results") / tag
    out.mkdir()
    adapter = Path("/results") / trained
    expected = (root / "competition/metric_twins/claims/act/results/weights.sha256").read_text().strip()
    with (adapter / "adapter_model.safetensors").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError("Wrong pilot adapter")
    tok, model = load_base()
    for name, weights in [("base", None), ("trained", adapter)]:
        choose = decoder(tok, model, weights)
        rollout(out / (name + ".jsonl"), choose, states=sessions())
        volume.commit()
        with (out / (name + "-guard.attempts.jsonl")).open("x") as log:
            rollout(out / (name + "-guard.jsonl"), guarded(choose, log), states=sessions())
        volume.commit()
