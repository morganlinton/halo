"""Copy completed prediction files and training evidence from a private Modal volume."""

import argparse
import ast
import gzip
import json
import os
import re
import tempfile
from pathlib import Path

import modal


def clean(raw):
    text = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", raw.decode(errors="replace"))
    return re.sub(r'(https?://[^\s?"<>]+)\?[^\s"<>]+', r"\1?[redacted]", text)


def collect(volume, root, seed, *, units=False):
    name = f"seed-{seed}"
    root.mkdir(parents=True, exist_ok=True)
    if (root / name).exists():
        raise FileExistsError(root / name)

    def read(path):
        return b"".join(volume.read_file(f"{name}/{path}"))

    counts = {}
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        out = Path(tmp) / name
        out.mkdir()
        names = ("scope-vanilla", "scope-paired", "units-paired") if units else ("columns-vanilla", "columns-paired")
        for arm in ("base", *(f"{n}-{seed}" for n in names)):
            raw = read(arm + ".jsonl")
            if len(raw.splitlines()) != 64:
                raise ValueError(f"Incomplete predictions for {arm}")
            (out / (arm + ".jsonl")).write_bytes(raw)
            if arm == "base":
                continue
            folder = out / arm
            folder.mkdir()
            for filename in ("config.yaml", "trainer_state.json"):
                (folder / filename).write_bytes(read(f"{arm}/{filename}"))
            log = clean(read(f"{arm}/train.log"))
            (folder / "train.log.gz").write_bytes(gzip.compress(log.encode(), mtime=0))
            state = json.loads((folder / "trainer_state.json").read_text())
            marker = "{'train_runtime'"
            line = next(line for line in reversed(log.splitlines()) if marker in line)
            counts[arm] = {
                "steps": state["global_step"],
                "epoch": state["epoch"],
                "training": ast.literal_eval(line[line.index(marker) :]),
            }
        (out / "training-counts.json").write_text(json.dumps(counts, indent=2) + "\n")
        out.rename(root / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("seed", type=int)
    parser.add_argument("--units", action="store_true")
    args = parser.parse_args()
    collect(
        modal.Volume.from_name(
            os.environ.get(
                "GLIMMER_REPAIR_VOLUME", "glimmer-repair-units-results" if args.units else "glimmer-repair-columns-results"
            )
        ),
        args.root,
        args.seed,
        units=args.units,
    )
