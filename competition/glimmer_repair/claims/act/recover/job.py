"""One bounded private run. Save each completed comparison before starting the next."""

import hashlib
import json
import shutil
import subprocess
import tarfile
import time
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-recover-after-pass")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=4620,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str, pilot: str):
    if not tag.isalnum() or not pilot.isalnum():
        raise ValueError("Use alphanumeric names")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    out = Path("/results") / tag
    out.mkdir()
    previous = Path("/results") / pilot

    def digest(path):
        with path.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest()

    if (
        digest(previous / "adapter_model.safetensors")
        != (root / "competition/glimmer_repair/claims/act/results/weights.sha256").read_text().strip()
    ):
        raise ValueError("Wrong previous adapter")
    module = "competition.glimmer_repair.claims.act.recover."
    start = time.monotonic()

    def call(*args):
        subprocess.run(["python3", "-u", "-m", *args], cwd=root, check=True)

    def complete(name):
        with (out / "elapsed.tsv").open("a") as f:
            f.write(f"{name}\t{time.monotonic() - start:.3f}\n")
        volume.commit()

    practice = root / "practice"
    call(module + "practice", practice)
    call(module + "validate", practice, out / "training.json")
    call(module + "predict", out / "base.jsonl")
    complete("base")
    call(module + "predict", out / "previous.jsonl", "--adapter", previous)
    complete("previous")
    for seed in (41, 73, 107):
        for arm in ("ordinary", "recovery") if seed == 73 else ("recovery", "ordinary"):
            name = f"{arm}-{seed}"
            dest = out / name
            dest.mkdir()
            trained = root / name
            call("competition.glimmer_repair.muse.train", "vanilla", str(seed), practice / arm, trained)
            (checkpoint,) = trained.glob("checkpoint-*")
            for file in ("adapter_config.json", "adapter_model.safetensors", "trainer_state.json"):
                shutil.copyfile(checkpoint / file, dest / file)
            shutil.copyfile(trained.with_suffix(".yaml"), dest / "config.yaml")
            if json.loads((dest / "trainer_state.json").read_text())["global_step"] != 12:
                raise ValueError("Unexpected training length")
            (dest / "weights.sha256").write_text(digest(dest / "adapter_model.safetensors") + "\n")
            complete(name + "-trained")
            call(module + "predict", out / (name + ".jsonl"), "--adapter", dest)
            complete(name)
            shutil.rmtree(trained)
    for seed in (41, 73, 107):
        name = f"recovery-{seed}"
        call(module + "predict", out / (name + "-blind.jsonl"), "--adapter", out / name, "--blind")
        complete(name + "-blind")
