"""One bounded H200, independent Halo processes and durable per-arm outputs."""

import hashlib
import os
import subprocess
import tarfile
import time
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-evidence-to-edit")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=int(os.environ.get("EVIDENCE_TIMEOUT", "5050")),
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str, study: str = "", infer: bool = False):
    if not tag.isalnum():
        raise ValueError("Invalid run name")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    out = Path("/results") / tag
    out.mkdir()
    start = time.monotonic()
    module = "competition.glimmer_repair.claims.act.evidence."
    if study:
        if not study.isalnum():
            raise ValueError("Invalid study name")
        subprocess.run(
            [
                "python3",
                "-u",
                "-m",
                module + "challenge_run",
                out,
                Path("/results") / study,
                *(["--infer"] if infer else []),
            ],
            cwd=root,
            check=True,
        )
        volume.commit()
        return
    practice = Path("/tmp/practice")

    def save(name):
        with (out / "elapsed.tsv").open("a") as f:
            f.write(f"{name}\t{time.monotonic() - start:.3f}\n")
        volume.commit()

    def predict(name, *args):
        subprocess.run(["python3", "-u", "-m", module + "run", out, name, *args], cwd=root, check=True)
        save(name)

    subprocess.run(
        ["python3", "-m", module + "practice", practice, "--measure", out / "training.json"], cwd=root, check=True
    )
    save("practice")
    predict("base")
    old = Path("/results/recover01/recovery-41")
    expected = root / "competition/glimmer_repair/claims/act/recover/results/recovery-41/weights.sha256"
    with (old / "adapter_model.safetensors").open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != expected.read_text().strip():
        raise ValueError("Wrong earlier adapter")
    predict("previous", "--adapter", old)
    for seed in (41, 73, 107):
        for arm in ("direct", "compare") if seed == 73 else ("compare", "direct"):
            name = f"{arm}-{seed}"
            subprocess.run(
                ["python3", "-u", "-m", module + "run", out, name, "--train", practice], cwd=root, check=True
            )
            save(name + "-trained")
            predict(name, "--adapter", out / name, "--conditions", "full", "blind", "infer")
