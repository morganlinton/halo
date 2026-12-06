import json

import yaml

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
