import json
import re

import pytest
import yaml

from .package import stage
from .residuals import summarize
from .thresholds import fixed_voters
from .world import ROOT


def test_wrong_finishes_by_installation():
    result = summarize()
    assert result["wrong"] == result["wrong_prediction"] == 39
    assert result["requests"] == 38 and result["pairs"] == 35
    assert result["passed_one_vote"] == 1
    assert result["matches_opposite_request"] == 20
    assert result["differs_on_given_probe"] == 35
    assert result["both_extra_predictions_correct"] == 36
    (survivor,) = result["survivors"]
    assert survivor["id"] == "96fc3131b4e731/0/00"
    assert survivor["examples"] == [[":", ":", "Q", "Q"], ["Q-", ":", "Q", "Q"], ["a-", "a", "a", "a"]]
    assert result["requests_by_wrong_installation_count"] == {1: 37, 2: 1}
    for key, expected in zip(("00", "01", "10", "11"), ((302, 38), (232, 1), (179, 0), (295, 0)), strict=True):
        row = result["installations"][key]
        assert (row["verified"], row["wrong"]) == expected
        assert row["attempts"] == sum(expected) + row["withheld_or_timeout"] == 358


def test_cards_and_wrong_checkpoint(tmp_path):
    for name in ("selected", "training", "evaluation"):
        card = (ROOT / "cards" / f"{name}.md").read_text()
        assert yaml.safe_load(card.split("---", 2)[1])["license"] == "apache-2.0"
        assert "White Circle Halo Competition" in card
        assert "https://huggingface.co/spaces/morganlinton/when-should-a-coding-agent-say-done" in card
    with pytest.raises(ValueError, match="archived selected adapter"):
        stage(tmp_path / "release", ROOT / "selected.yaml")
    assert not (tmp_path / "release").exists()


def test_space_table_matches_saved_policies():
    article = (ROOT.parents[4] / "space/index.html").read_text()
    original = json.loads((ROOT / "results/retry-review.json").read_text())["final"]["plan1-503"]
    middle = json.loads((ROOT / "results/thresholds.json").read_text())["503"]["1"]
    external = json.loads((ROOT / "independent_results/summary.json").read_text())
    policies = [
        original["writer"],
        original["review"],
        original["retry"],
        middle,
        original["agreement"],
        external["retry"],
        external["direct"],
    ]
    pooled, selected = re.findall(r"<table>(.*?)</table>", article, re.S)

    def cells(table):
        return [int(value.replace(",", "")) for value in re.findall(r"<td>([0-9,]+)</td>", table)]

    fields = ("verified", "wrong", "withheld_or_timeout")
    assert cells(selected) == [row[key] for row in policies for key in fields]
    thresholds = json.loads((ROOT / "results/thresholds.json").read_text())
    writers = json.loads((ROOT / "results/retry-review.json").read_text())["final"]
    groups = [[writers[f"plan1-{seed}"]["writer"] for seed in thresholds]]
    groups.extend([[levels[k] for levels in thresholds.values()] for k in ("0", "1", "2")])
    assert cells(pooled) == [sum(row[key] for row in group) for group in groups for key in fields]


def test_fixed_voter_replay_preserves_denominators():
    rows = fixed_voters()
    assert rows == json.loads((ROOT / "results/fixed-voters.json").read_text())
    assert set(rows) == {"503", "547", "593"}
    for writer, voters in rows.items():
        assert set(voters) == set(rows) - {writer}
        for result in voters.values():
            assert result["verified"] + result["wrong"] + result["withheld_or_timeout"] == 1432
    assert rows["503"]["547"]["wrong"] == 1
    assert rows["503"]["593"]["wrong"] == 0
