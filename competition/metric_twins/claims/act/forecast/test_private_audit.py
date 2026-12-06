import pytest
import yaml

from competition.metric_twins.claims.act.forecast import historical, private_audit
from competition.metric_twins.claims.act.forecast.scale import thresholds


def test_saved_measurements_and_brief():
    private_audit.verify()


def test_opening_balance_cannot_be_reported_as_spending():
    manifest = yaml.safe_load((private_audit.ENTRY / "submission.yaml").read_text())
    ledger = (private_audit.ROOT / "DECEMBER.md").read_text()
    note = manifest["extra"]["posted_credits_usd"]
    with pytest.raises(ValueError, match="Hugging Face"):
        private_audit.balances(ledger, note.replace("Hugging Face 95.08", "Hugging Face 95.50"))


def test_historical_duplicate_rejected():
    item = {"label": "Earlier", "baseline": 1, "value": 2}
    with pytest.raises(ValueError, match="Duplicate"):
        historical.verify([item, item])


def test_threshold_replay_is_nested():
    for rows in thresholds.summarize().values():
        for lower, higher in (("0", "1"), ("1", "2")):
            for field in ("verified", "wrong", "whole_pair"):
                assert rows[higher].get(field, 0) <= rows[lower].get(field, 0)
            assert rows[higher]["withheld_or_timeout"] >= rows[lower]["withheld_or_timeout"]
