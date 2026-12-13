"""Private inference on prompt-only input using the same pinned image."""

import hashlib
import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path

import modal

from competition.glimmer_repair.effort.audit.cell.modal_run import image, volume

app = modal.App("halo-prompt-check")
if modal.is_local():
    image = image.add_local_file(os.environ["CHECK_QUESTIONS"], "/input/questions.jsonl")


@app.function(
    image=image,
    gpu="H200",
    cpu=(2, 4),
    memory=(32768, 81920),
    volumes={"/results": volume},
    timeout=6000,
    startup_timeout=180,
    retries=0,
    max_containers=1,
    single_use_containers=True,
    serialized=True,
    include_source=False,
)
def compare(study: str = "prompt"):
    if study not in ("prompt", "switch"):
        raise ValueError(study)
    root = Path("/tmp/source")
    root.mkdir()
    with tarfile.open("/input/source.tar.gz") as archive:
        archive.extractall(root, filter="data")
    parent = Path("/results")
    out = parent / ("prompt-check-v1" if study == "prompt" else "switch-check-v1")
    out.mkdir()
    rows = Path("/input/questions.jsonl").read_text().splitlines()
    paths = {
        "base": None,
        "selected": parent / "selected",
        **{
            arm + "-" + s: parent / "verifier-v1" / s / arm
            for s in ("41", "42", "43")
            for arm in ("single", "twin", "shuffled")
        },
    }
    if study == "switch":
        del paths["selected"]
    hashes = {}
    for name, p in paths.items():
        if p:
            with (p / "adapter_model.safetensors").open("rb") as stream:
                hashes[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    (out / "weights.json").write_text(json.dumps(hashes, indent=2) + "\n")
    for name, p in paths.items():
        sys.stdout.write(name + "\n")
        selected = [
            s for s in rows if name == "base" or json.loads(s)["id"].startswith("sql/") == (name == "selected")
        ]
        source = Path("/tmp/requests.jsonl")
        source.write_text("\n".join(selected) + "\n")
        subprocess.run(
            [
                "python3",
                "-u",
                "-m",
                "competition.glimmer_repair.muse.predict",
                source,
                out / (name + ".jsonl"),
                "--seed",
                "41",
                *(["--adapter", p] if p else []),
            ],
            cwd=root,
            check=True,
        )
        volume.commit()
