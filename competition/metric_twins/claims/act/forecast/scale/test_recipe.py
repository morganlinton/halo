import json
import sys
from unittest.mock import patch

import yaml

from competition.metric_twins.muse import train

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
