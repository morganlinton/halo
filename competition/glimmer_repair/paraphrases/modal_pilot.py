"""Train the frozen arms and run development inference on one Modal H200."""

import hashlib
import json
import os
import shutil
import subprocess
import tarfile
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
BASE = "db5cca3f2f529557a50dc9c76d116469dfbbdb32"
HOPPER = "public.ecr.aws/whitecircle/halo@sha256:aaeab65bf047504335f83964f88e41575e0d7d4b7e3562392b68f297701425c5"
STUDY = os.environ.get("GLIMMER_REPAIR_DESIGN", "paraphrase")
EXPOSURES = {
    "paraphrase": ("repeat", "rephrase"),
    "layout": ("fixed", "rotate"),
    "columns": ("columns",),
    "units": ("scope", "units"),
}[STUDY]
SEALS = {
    "paraphrase": HERE,
    "layout": HERE.parent / "schema_practice",
    "columns": HERE.parent / "columns",
    "units": HERE.parent / "units",
}[STUDY]
app = modal.App(f"glimmer-repair-{STUDY}-pilot")
volume = modal.Volume.from_name(
    os.environ.get("GLIMMER_REPAIR_VOLUME", f"glimmer-repair-{STUDY}-results"), create_if_missing=True, version=2
)
image = (
    modal.Image.from_registry(HOPPER)
    .entrypoint([])
    .env(
        {
            "GLIMMER_REPAIR_DESIGN": STUDY,
            "PYTHONPATH": "/tmp/pilot-src",
            "HF_HOME": "/tmp/pilot-model",
            "WANDB_DISABLED": "true",
            "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True",
            "TOKENIZERS_PARALLELISM": "false",
            "HF_HUB_DISABLE_TELEMETRY": "1",
            "HF_HUB_DISABLE_PROGRESS_BARS": "1",
            "PYTHONUNBUFFERED": "1",
        }
    )
)
if modal.is_local():
    study = Path(os.environ["GLIMMER_REPAIR_STUDY"]).resolve()
    seal = json.loads((SEALS / "seal.json").read_text())
    archive = study / "halo-base.tar.gz"
    subprocess.run(
        [
            "git",
            "archive",
            "--format=tar.gz",
            "-o",
            str(archive),
            BASE,
            "halo",
            "scripts/training",
            "jinja-templates",
            "examples/sft/muse_glimmer",
        ],
        cwd=HERE.parents[2],
        check=True,
    )
    image = image.add_local_file(archive, "/pilot-input/halo-base.tar.gz")
    for name, path in [(n, study / "inputs" / n) for n in seal["training"]] + [
        ("prompts.jsonl", study / "dev/prompts.jsonl")
    ]:
        expected = seal["dev"]["prompts"] if name == "prompts.jsonl" else seal["training"][name]
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected pilot input: {name}")
        image = image.add_local_file(path, "/pilot-input/" + name)
    for script in ("train.py", "predict.py"):
        image = image.add_local_file(HERE.parent / "muse" / script, "/pilot-input/" + script)


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout={"columns": 32, "units": 35}.get(STUDY, 45) * 60,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def pilot(seed: int = 41):
    source = Path("/tmp/pilot-src")
    source.mkdir()
    with tarfile.open("/pilot-input/halo-base.tar.gz") as archive:
        archive.extractall(source, filter="data")
    destination = Path("/results") / f"seed-{seed}"
    destination.mkdir(exist_ok=False)
    subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv"], check=True)
    checkpoints = {}
    for exposure in EXPOSURES:
        for arm in ("vanilla", "paired"):
            if STUDY == "units" and exposure == "units" and arm == "vanilla":
                continue  # Same independent examples as scope-vanilla.
            name = f"{exposure}-{arm}-{seed}"
            run = Path("/tmp") / name
            saved = destination / name
            saved.mkdir()
            with (saved / "train.log").open("w") as log:
                subprocess.run(
                    ["python3", "-u", "/pilot-input/train.py", arm, str(seed), "/pilot-input/" + exposure, str(run)],
                    cwd=source,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    check=True,
                )
            (checkpoint,) = run.glob("checkpoint-*")
            for filename in ("adapter_config.json", "adapter_model.safetensors", "trainer_state.json"):
                shutil.copyfile(checkpoint / filename, saved / filename)
            shutil.copyfile(run.with_suffix(".yaml"), saved / "config.yaml")
            volume.commit()
            checkpoints[name] = saved
            shutil.rmtree(run)
    for name in ("base", *checkpoints):
        cmd = [
            "python3",
            "-u",
            "/pilot-input/predict.py",
            "/pilot-input/prompts.jsonl",
            str(destination / (name + ".jsonl")),
        ]
        if name != "base":
            cmd.extend(["--adapter", str(checkpoints[name])])
        subprocess.run(cmd, cwd=source, check=True)
        volume.commit()
    return f"{len(checkpoints)} adapters trained and {len(checkpoints) + 1} development prediction files saved."
