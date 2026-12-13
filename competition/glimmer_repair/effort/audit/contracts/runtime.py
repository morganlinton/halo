"""Shared Halo job body loaded from the frozen archive inside the worker."""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path


def train_compare(
    root, volume, seed, study, module_name, arms, extra, *, separate=False, paired=(), include_selected=True
):
    dest = Path("/results") / study / str(seed)
    dest.mkdir(parents=True)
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
        run("prepare", [module_name, data], out)
    for filename in [a + "-prompts.jsonl" for a in arms] if separate else ["prompts.jsonl"]:
        shutil.copyfile(data / filename, dest / filename)
    volume.commit()
    for arm in arms:
        trained = Path("/tmp") / arm
        run("train-" + arm, ["muse.train", "paired" if arm in paired else "vanilla", str(seed), data / arm, trained])
        (checkpoint,) = trained.glob("checkpoint-*")
        saved = dest / arm
        saved.mkdir()
        for name in ("adapter_config.json", "adapter_model.safetensors", "trainer_state.json"):
            shutil.copyfile(checkpoint / name, saved / name)
        shutil.copyfile(trained.with_suffix(".yaml"), saved / "config.yaml")
        volume.commit()
        shutil.rmtree(trained)

    models = {**extra, **{arm: dest / arm for arm in arms}}
    if seed == 41 and separate:
        models = {**{"base-" + a: None for a in arms}, **models}
    elif seed == 41 and include_selected:
        selected = Path("/results/selected")
        models = {"base": None, "selected": selected, **models}
    elif seed == 41:
        models = {"base": None, **models}
    hashes = {
        name: hashlib.file_digest((path / "adapter_model.safetensors").open("rb"), "sha256").hexdigest()
        for name, path in models.items()
        if path
    }
    if (
        seed == 41
        and not separate
        and include_selected
        and hashes["selected"] != "273c938a3c92f9ccc992e12d4280e399cc976ce3bf9a6f712c581585dc0ee51e"
    ):
        raise ValueError("Selected weights changed")
    (dest / "weights.json").write_text(json.dumps(hashes, indent=2) + "\n")
    for arm, path in models.items():
        run(
            "predict-" + arm,
            [
                "muse.predict",
                data / (arm.removeprefix("base-") + "-prompts.jsonl" if separate else "prompts.jsonl"),
                dest / (arm + ".jsonl"),
                "--seed",
                "41",
                *(["--adapter", path] if path else []),
            ],
        )
    volume.commit()
    return seed
