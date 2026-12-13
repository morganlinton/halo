"""Assemble three local Hub folders without network access or uploads."""

import argparse
import json
import shutil
from pathlib import Path

from .run import digest, prepare
from .world import ROOT


def stage(out, weights):
    reference = ROOT / "results/plan1-503"
    expected = (reference / "weights.sha256").read_text().strip()
    if digest(weights) != expected:
        raise ValueError("Only the archived selected adapter belongs in this package")
    out.mkdir()
    train = out / "training"
    prepare(train, "plan", 503, 1)
    if json.loads((train / "fit.json").read_text()) != json.loads((reference / "fit.json").read_text()):
        raise ValueError("Training metadata mismatch")
    evaluation = out / "evaluation"
    evaluation.mkdir()
    for name in ("dev.json", "final.json"):
        shutil.copyfile(ROOT / name, evaluation / name)
    model = out / "selected"
    model.mkdir()
    for name in ("adapter_config.json", "weights.sha256"):
        shutil.copyfile(reference / name, model / name)
    target = model / "adapter_model.safetensors"
    shutil.copyfile(weights, target)
    if digest(target) != expected:
        raise ValueError("Copied weights failed verification")
    for folder in (train, evaluation, model):
        shutil.copyfile(ROOT / "cards/LICENSE", folder / "LICENSE")
        shutil.copyfile(ROOT / "cards" / f"{folder.name}.md", folder / "README.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("weights", type=Path)
    args = parser.parse_args()
    stage(args.out, args.weights)
