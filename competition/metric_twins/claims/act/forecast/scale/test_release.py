import pytest
import yaml

from .package import stage
from .residuals import summarize
from .world import ROOT


def test_wrong_finishes_by_installation():
    result = summarize()
    assert result["wrong"] == result["wrong_prediction"] == 39
    assert result["requests"] == 38 and result["pairs"] == 35
    assert result["passed_one_vote"] == 1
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
        assert "https://huggingface.co/spaces/morganlinton/metric-twins" in card
    with pytest.raises(ValueError, match="archived selected adapter"):
        stage(tmp_path / "release", ROOT / "selected.yaml")
    assert not (tmp_path / "release").exists()
