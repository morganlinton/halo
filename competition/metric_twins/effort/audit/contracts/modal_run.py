"""Use the pinned Halo image and private volume from the one-cell study."""

import hashlib
import json
import shutil
import subprocess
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
    dest = Path("/results/contracts-v1") / str(seed)
    dest.mkdir(parents=True)
    data = Path("/tmp/build")
    module = "competition.metric_twins"

    def run(name, args, output=None):
        sys.stdout.write(name + "\n")
        with (dest / (name + ".log")).open("w") as log:
            try:
                subprocess.run(
                    ["python3", "-u", "-m", module + "." + args[0], *args[1:]],
                    cwd=root,
                    stdout=output or log,
                    stderr=log,
                    check=True,
                )
            finally:
                volume.commit()

    with (dest / "training.json").open("w") as out:
        run("prepare", ["effort.audit.contracts.data", data], out)
    shutil.copyfile(data / "prompts.jsonl", dest / "prompts.jsonl")
    volume.commit()
    for arm in ARMS:
        trained = Path("/tmp") / arm
        run("train-" + arm, ["muse.train", "vanilla", str(seed), data / arm, trained])
        (checkpoint,) = trained.glob("checkpoint-*")
        saved = dest / arm
        saved.mkdir()
        for name in ("adapter_config.json", "adapter_model.safetensors", "trainer_state.json"):
            shutil.copyfile(checkpoint / name, saved / name)
        shutil.copyfile(trained.with_suffix(".yaml"), saved / "config.yaml")
        volume.commit()
        shutil.rmtree(trained)

    models = {arm: dest / arm for arm in ARMS}
    if seed == 41:
        selected = Path("/results/selected")
        models = {"base": None, "selected": selected, **models}
    hashes = {
        name: hashlib.file_digest((path / "adapter_model.safetensors").open("rb"), "sha256").hexdigest()
        for name, path in models.items()
        if path
    }
    if seed == 41 and hashes["selected"] != "273c938a3c92f9ccc992e12d4280e399cc976ce3bf9a6f712c581585dc0ee51e":
        raise ValueError("Selected weights changed")
    (dest / "weights.json").write_text(json.dumps(hashes, indent=2) + "\n")
    for arm, path in models.items():
        run(
            "predict-" + arm,
            [
                "muse.predict",
                data / "prompts.jsonl",
                dest / (arm + ".jsonl"),
                "--seed",
                "41",
                *(["--adapter", path] if path else []),
            ],
        )
    volume.commit()
    return seed
