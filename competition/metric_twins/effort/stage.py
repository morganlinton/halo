"""Assemble a private candidate from verified files. This command has no upload step."""

import argparse
import shutil
import tempfile
from pathlib import Path

from .rehearse import check_adapter, digest
from .workflows import HERE

LICENSE_SHA = "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"


def stage(adapter, inputs, output):
    if output.exists():
        raise FileExistsError(output)
    expected = dict(line.split()[::-1] for line in (HERE / "inputs.sha256").read_text().splitlines())
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root = Path(tmp) / "candidate"
        model, data = root / "model", root / "training"
        model.mkdir(parents=True)
        data.mkdir()
        for folder in (model, data):
            shutil.copyfile(adapter / "LICENSE", folder / "LICENSE")
            if digest(folder / "LICENSE") != LICENSE_SHA:
                raise ValueError("Unexpected license")
            shutil.copyfile(HERE / "cards" / (folder.name + ".md"), folder / "README.md")
        for name in ("adapter_model.safetensors", "adapter_config.json"):
            shutil.copyfile(adapter / name, model / name)
        check_adapter(model)
        for name in ("vanilla.jsonl", "paired.jsonl"):
            shutil.copyfile(inputs / name, data / name)
            if digest(data / name) != expected[name]:
                raise ValueError(f"Training bytes changed in {name}")
        files = sorted(p for p in root.glob("*/*") if p.is_file())
        (root / "SHA256SUMS").write_text("".join(f"{digest(p)}  {p.relative_to(root)}\n" for p in files))
        root.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("adapter", "inputs", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    stage(args.adapter, args.inputs, args.output)
