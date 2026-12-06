"""One bounded H200, independent Halo processes and durable per-arm outputs."""

import os
import subprocess
import sys
import tarfile
import time
from pathlib import Path

import modal

from competition.metric_twins.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-evidence-to-edit")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=5050,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str):
    if not tag.isalnum():
        raise ValueError("Invalid run name")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    os.chdir(root)
    sys.path.insert(0, str(root))
    from competition.metric_twins.claims.act.evidence.practice import SEEDS  # noqa: PLC0415
    from competition.metric_twins.claims.act.evidence.run import digest, train  # noqa: PLC0415

    out = Path("/results") / tag
    out.mkdir()
    start = time.monotonic()
    module = "competition.metric_twins.claims.act.evidence."
    practice = Path("/tmp/practice")

    def save(name):
        with (out / "elapsed.tsv").open("a") as f:
            f.write(f"{name}\t{time.monotonic() - start:.3f}\n")
        volume.commit()

    def predict(name, *args):
        subprocess.run(["python3", "-u", "-m", module + "run", out, name, *args], check=True)
        save(name)

    subprocess.run(["python3", "-m", module + "practice", practice, "--measure", out / "training.json"], check=True)
    save("practice")
    predict("base")
    old = Path("/results/recover01/recovery-41")
    expected = root / "competition/metric_twins/claims/act/recover/results/recovery-41/weights.sha256"
    if digest(old / "adapter_model.safetensors") != expected.read_text().strip():
        raise ValueError("Wrong earlier adapter")
    predict("previous", "--adapter", old)
    for seed in SEEDS:
        for arm in ("direct", "compare") if seed == 73 else ("compare", "direct"):
            name = f"{arm}-{seed}"
            train(out, practice, arm, seed)
            save(name + "-trained")
            predict(name, "--adapter", out / name, "--conditions", "full", "blind", "infer")
