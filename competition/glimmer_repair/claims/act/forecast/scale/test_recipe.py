import json
import subprocess
import sys
from unittest.mock import patch

import yaml

from competition.glimmer_repair.muse import train

from .drift import FIELDS, compare
from .run import prepare
from .world import ROOT


def test_selected_training_rows_and_portable_recipe(tmp_path):
    reference = ROOT / "results/plan1-503"
    out = tmp_path / "fit"
    prepare(out, "plan", 503, 1)
    assert json.loads((out / "fit.json").read_text()) == json.loads((reference / "fit.json").read_text())
    config = yaml.safe_load((reference / "config.yaml").read_text())
    config.update(dataset=["/tmp/repair-fit/plan/vanilla.jsonl"], output_dir="/tmp/repair-model")
    assert yaml.safe_load((ROOT / "selected.yaml").read_text()) == config


def test_actual_halo_launch_matches_portable_recipe(tmp_path, monkeypatch):
    target = tmp_path / "model"
    monkeypatch.setattr(sys, "argv", ["train", "vanilla", "503", str(tmp_path), str(target)])
    with patch.object(train.subprocess, "run") as launch:
        train.main()
    recipe = target.with_suffix(".yaml")
    launch.assert_called_once_with([sys.executable, "-u", "scripts/training/sft.py", str(recipe)], check=True)
    expected = yaml.safe_load((ROOT / "selected.yaml").read_text())
    expected.update(dataset=[str(tmp_path.resolve() / "vanilla.jsonl")], output_dir=str(target.resolve()))
    assert yaml.safe_load(recipe.read_text()) == expected


def test_training_prefix_distinguishes_rounding_from_drift():
    original = [{**dict.fromkeys(FIELDS, 1.23449), "step": 1}]
    replay = [{**dict.fromkeys(FIELDS, 1.234), "step": 1, "matches": True}]
    assert not any(compare(original, replay)["first_displayed_difference"].values())
    replay[0].update(loss=1.235, matches=False)
    assert compare(original, replay)["first_displayed_difference"]["loss"]["step"] == 1


def test_comparison_rejects_missing_or_corrupt_adapter_before_inference(tmp_path):
    out = tmp_path / "scores"
    command = ["bash", str(ROOT / "compare.sh"), str(out), str(tmp_path)]
    missing = subprocess.run(command, capture_output=True, text=True)
    assert missing.returncode and "Missing or empty" in missing.stderr
    assert not out.exists()
    for name in ("adapter_config.json", "adapter_model.safetensors", "weights.sha256"):
        (tmp_path / name).write_text("invalid")
    corrupt = subprocess.run(command, capture_output=True, text=True)
    assert corrupt.returncode and "digest mismatch" in corrupt.stderr
    assert not out.exists()
