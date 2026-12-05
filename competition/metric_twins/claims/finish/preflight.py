"""Verify local release bytes and list open publication fields. No network access."""

import argparse
import json
import sys
from pathlib import Path

import yaml

from ...effort.preflight import hashes, outstanding
from ...effort.rehearse import digest
from ..score import read
from .confirm import panels

HERE = Path(__file__).resolve().parent


def verify_inventory(folder):
    files = list(folder.rglob("*"))
    if any(p.is_symlink() for p in files):
        raise ValueError("Unexpected symlink")
    actual = {p.relative_to(folder).as_posix() for p in files if p.is_file()}
    expected = hashes(folder / "SHA256SUMS")
    if actual != set(expected) | {"SHA256SUMS"}:
        raise ValueError("Checksum inventory differs from package")
    for name, value in expected.items():
        if digest(folder / name) != value:
            raise ValueError(f"Changed file {name}")
    return len(expected)


def verify(folder, manifest):
    count = verify_inventory(folder)
    root = HERE / "results"
    pending = outstanding(manifest)
    for name in ("decision", "evidence", "varied"):
        logs = root / ("field/evidence" if name == "varied" else "scope/" + name)
        weights = folder / name / "adapter_model.safetensors"
        config = json.loads((folder / name / "adapter_config.json").read_text())
        recipe = yaml.safe_load((logs / "config.yaml").read_text())
        if digest(weights) != (logs / "weights.txt").read_text().strip():
            raise ValueError(f"Wrong checkpoint {name}")
        if (config["base_model_name_or_path"], config["revision"], config["peft_type"], config["r"]) != (
            recipe["model_name_or_path"],
            recipe["model_revision"],
            "LORA",
            recipe["lora_r"],
        ):
            raise ValueError(f"Wrong model or adapter settings for {name}")
        training = json.loads((logs / "training.json").read_text())
        if digest(folder / "training" / (name + ".jsonl")) != training["sha256"]:
            raise ValueError(f"Wrong practice records {name}")
    for name, tasks in panels().items():
        if read(folder / "evaluation" / (name + ".jsonl")) != tasks:
            raise ValueError(f"Wrong evaluation records {name}")
    for name in ("varied", "decision", "evidence", "training", "evaluation"):
        card = (folder / name / "README.md").read_text()
        if "White Circle Halo Competition" not in card:
            raise ValueError(f"Missing competition attribution in {name}")
        if "private research draft" in card.lower():
            pending.append("Review draft card for " + name)
    return {"local_files_checked": count, "pending": pending, "public_access_checked": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    result = verify(args.package, yaml.safe_load((HERE.parents[2] / "submission.yaml").read_text()))
    sys.stdout.write(json.dumps(result, indent=2) + "\n")
    sys.exit(int(bool(result["pending"])))
