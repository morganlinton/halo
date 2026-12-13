"""Score all frozen models, with only schema and question visible."""

import json
import subprocess
import sys
from pathlib import Path

from .....generate import dump_rows
from ....rehearse import digest
from .design import prompts


def models(root):
    return {
        "base": None,
        "selected": root / "selected",
        **{
            f"{a}-{s}": root / study / str(s) / a
            for study, arms in [
                ("contracts-v1", ("direct", "neutral", "contract")),
                ("retry-v1", ("nested", "staged")),
            ]
            for s in (41, 42, 43)
            for a in arms
        },
    }


def run(root):
    out = root / "handoff-v1"
    out.mkdir()
    paths = models(root)
    hashes = {k: digest(p / "adapter_model.safetensors") for k, p in paths.items() if p}
    (out / "weights.json").write_text(json.dumps(hashes, indent=2) + "\n")
    source = out / "prompts.jsonl"
    dump_rows(source, prompts())
    for name, path in paths.items():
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
