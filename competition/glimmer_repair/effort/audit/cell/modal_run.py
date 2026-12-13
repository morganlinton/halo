"""Run one frozen seed per private Modal job."""

import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import modal

app = modal.App("halo-one-cell")
volume = modal.Volume.from_name(os.environ.get("CELL_VOLUME", "halo-one-cell-v1"), create_if_missing=True, version=2)
image = (
    modal.Image.from_registry(
        "public.ecr.aws/whitecircle/halo@sha256:aaeab65bf047504335f83964f88e41575e0d7d4b7e3562392b68f297701425c5"
    )
    .entrypoint([])
    .env(
        {
            "PYTHONPATH": "/tmp/source",
            "HF_HOME": "/tmp/models",
            "WANDB_DISABLED": "true",
            "TOKENIZERS_PARALLELISM": "false",
            "HF_HUB_DISABLE_TELEMETRY": "1",
            "HF_HUB_DISABLE_PROGRESS_BARS": "1",
            "PYTHONUNBUFFERED": "1",
            "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True",
        }
    )
)
if modal.is_local():
    image = image.add_local_file(os.environ["CELL_SOURCE"], "/input/source.tar.gz")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=2700,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def pilot(seed: int):
    if seed not in (41, 42, 43):
        raise ValueError(seed)
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    dest = Path("/results") / str(seed)
    dest.mkdir()
    data = Path("/tmp/build")
    module = "competition.glimmer_repair"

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
        run("prepare", ["effort.audit.cell.data", data], out)
    shutil.copyfile(data / "prompts.jsonl", dest / "prompts.jsonl")
    volume.commit()
    for arm in ("plain", "agree", "expose"):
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
    for arm in (["base"] if seed == 41 else []) + ["plain", "agree", "expose"]:
        run(
            "predict-" + arm,
            [
                "muse.predict",
                data / "prompts.jsonl",
                dest / (arm + ".jsonl"),
                "--seed",
                "41",
                *(["--adapter", dest / arm] if arm != "base" else []),
            ],
        )
    volume.commit()
    return seed


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=2700,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def field_test():
    source = Path("/tmp/source")
    source.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(source, filter="data")
    subprocess.run(
        ["python3", "-m", "competition.glimmer_repair.effort.audit.cell.field_predict", "/results"],
        cwd=source,
        check=True,
    )
    volume.commit()
