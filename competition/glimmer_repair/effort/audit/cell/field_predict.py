"""Only the public schema and metric questions reach inference."""

import json
import subprocess
import sys
from pathlib import Path

from ...key_mix import digest
from ...rehearse import CONFIG_SHA
from .data import ARMS
from .field import prompts


def run(root):
    selected = root / "selected"
    if (
        digest(selected / "adapter_model.safetensors")
        != "273c938a3c92f9ccc992e12d4280e399cc976ce3bf9a6f712c581585dc0ee51e"
        or digest(selected / "adapter_config.json") != CONFIG_SHA
    ):
        raise ValueError("Selected weights changed")
    weights = {
        "base": None,
        "selected": selected,
        **{f"{arm}-{seed}": root / str(seed) / arm for seed in (41, 42, 43) for arm in ARMS},
    }
    out = root / "field"
    out.mkdir()
    manifest = {k: digest(v / "adapter_model.safetensors") for k, v in weights.items() if v}
    (out / "weights.json").write_text(json.dumps(manifest, indent=2) + "\n")
    source = out / "prompts.jsonl"
    source.write_text("".join(json.dumps(r) + "\n" for r in prompts()))
    for name, path in weights.items():
        sys.stdout.write(name + "\n")
        subprocess.run(
            [
                sys.executable,
                "-m",
                "competition.glimmer_repair.muse.predict",
                source,
                out / (name + ".jsonl"),
                "--seed",
                "41",
                *(["--adapter", path] if path else []),
            ],
            check=True,
        )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
