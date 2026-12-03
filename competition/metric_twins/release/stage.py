"""Stage the local model, dataset and static writeup in a new directory for review."""

import argparse
import hashlib
import json
import shutil
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from ..spending import fingerprint
from ..spending_v2.data import HERE as PRACTICE
from ..wording_pilot.pilot import build

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "wording_pilot"
MODEL_FILES = {
    "LICENSE": "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30",
    "adapter_model.safetensors": "0f5d30a157f379cde4b0faf2b55fc721790880083a1b0f7750d4a80cbafe353e",
    "adapter_config.json": "79cfeefbe165ca7da46f727ead60487d99b756ee9048638567258d87771f2683",
}


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def stage(practice, experiment, adapter, output):
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    seal = json.loads((PILOT / "seal.json").read_text())
    if fingerprint(practice, "train") != json.loads((PRACTICE / "fingerprints.json").read_text())["train"]:
        raise ValueError("Practice fixtures differ from the frozen training set")
    if fingerprint(experiment / "quiz", "test") != seal["test"]:
        raise ValueError("Quiz fixtures differ from the scored experiment")
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        root = Path(scratch) / "release"
        model, data = root / "model", root / "dataset"
        model.mkdir(parents=True)
        data.mkdir()
        for name, expected in MODEL_FILES.items():
            shutil.copyfile(adapter / name, model / name)
            if digest(model / name) != expected:
                raise ValueError(f"{name} differs from the selected checkpoint")
        shutil.copyfile(model / "LICENSE", data / "LICENSE")
        shutil.copyfile(HERE / "cards/model.md", model / "README.md")
        shutil.copyfile(HERE / "cards/dataset.md", data / "README.md")
        shutil.copytree(HERE / "space", root / "space")
        inputs = experiment / "inputs"
        for key, target in (("paired", "paired"), ("vanilla", "regular")):
            name = f"balanced_new/{key}.jsonl"
            shutil.copyfile(inputs / name, data / f"{target}.jsonl")
            if digest(data / f"{target}.jsonl") != seal["training"][name]:
                raise ValueError(f"Released {target} conversations differ from the actual training file")
        shutil.copyfile(inputs / "quiz.jsonl", data / "quiz-prompts.jsonl")
        if digest(data / "quiz-prompts.jsonl") != seal["prompts"]:
            raise ValueError("Quiz prompts differ from the scored prompts")
        generated = Path(scratch) / "checked-training"
        build(practice, PILOT / "reviewed.json", generated)
        with ZipFile(data / "sqlite-fixtures.zip", "x") as archive:
            for split, source, tasks in (
                ("train", practice, generated / "balanced_new/tasks.jsonl"),
                ("test", experiment / "quiz", experiment / "quiz/test.jsonl"),
            ):
                files = [(f"{split}.jsonl", tasks)]
                files.extend((p.relative_to(source).as_posix(), p) for p in sorted((source / split).rglob("*.sqlite")))
                for name, path in files:
                    # Stable timestamps keep repeated exports on one SQLite version byte-identical.
                    entry = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                    archive.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
        lines = [f"{digest(p)}  {p.relative_to(root)}\n" for p in sorted(root.rglob("*")) if p.is_file()]
        (root / "SHA256SUMS").write_text("".join(lines))
        root.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for arg in ("practice", "experiment", "adapter", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    stage(args.practice, args.experiment, args.adapter, args.output)
