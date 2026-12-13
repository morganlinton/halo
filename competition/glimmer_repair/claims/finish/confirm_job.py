"""One bounded private H200 job. Keep all repeats, with independent model loads."""

import hashlib
import os
import shutil
import subprocess
import tarfile
import time
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-finish-confirm")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=int(os.environ.get("FINISH_TIMEOUT", "2100")),
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def run(tag: str, varied: str):
    if not tag.isalnum() or not varied.isalnum():
        raise ValueError("Use alphanumeric run names")
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    out = Path("/results") / tag
    out.mkdir()
    selected = Path("/results") / varied / "evidence"
    with (selected / "adapter_model.safetensors").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != (selected / "weights.txt").read_text().strip():
            raise ValueError("Wrong adapter")
    start = time.monotonic()

    def call(*args):
        subprocess.run(["python3", "-u", *args], cwd=root, check=True)

    def predict(path, weights):
        code = "from competition.glimmer_repair.effort.audit.prompt_check.channel.predict import main;import sys;main('confirm.jsonl',sys.argv[1],sys.argv[2] or None,1024,direct_only=True)"
        call("-c", code, path, weights)
        with (out / "elapsed.tsv").open("a") as f:
            f.write(f"{path.relative_to(out)}\t{time.monotonic() - start:.3f}\n")
        volume.commit()

    call("-m", "competition.glimmer_repair.claims.validate", root / "vanilla.jsonl", out / "training.json")
    fresh = Path("/tmp/finish-evaluation")
    subprocess.run(
        ["bash", "competition/glimmer_repair/claims/finish/compare.sh", fresh, selected], cwd=root, check=True
    )
    if (fresh / "base/confirm.jsonl").read_bytes() != (root / "confirm.jsonl").read_bytes():
        raise ValueError("Regenerated prompts differ from frozen inputs")
    for arm in ("base", "selected"):
        shutil.copyfile(fresh / arm / "answers.jsonl", out / (arm + "0.jsonl"))
    (out / "elapsed.tsv").write_text(f"clean-pair\t{time.monotonic() - start:.3f}\n")
    volume.commit()
    for i in range(1, 3):
        predict(out / f"base{i}.jsonl", "")
        predict(out / f"selected{i}.jsonl", selected)
    for seed in (73, 107):
        dest = out / str(seed)
        dest.mkdir()
        trained = Path("/tmp") / str(seed)
        call("-m", "competition.glimmer_repair.muse.train", "vanilla", str(seed), root, trained)
        (checkpoint,) = trained.glob("checkpoint-*")
        for name in ("adapter_config.json", "adapter_model.safetensors", "trainer_state.json"):
            shutil.copyfile(checkpoint / name, dest / name)
        shutil.copyfile(trained.with_suffix(".yaml"), dest / "config.yaml")
        with (dest / "adapter_model.safetensors").open("rb") as f:
            (dest / "weights.txt").write_text(hashlib.file_digest(f, "sha256").hexdigest() + "\n")
        volume.commit()
        predict(dest / "answers.jsonl", dest)
        shutil.rmtree(trained)
