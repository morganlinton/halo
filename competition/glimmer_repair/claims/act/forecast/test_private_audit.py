import pytest
import yaml

from competition.glimmer_repair.claims.act.forecast import historical, private_audit
from competition.glimmer_repair.claims.act.forecast.scale import thresholds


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


def test_selected_replay_accounts_for_repairs_that_regressed():
    rows = thresholds.summarize(selected=True)
    writer, review, retry = (rows[k] for k in ("writer", "review", "retry"))
    assert review["wrong"] == 0
    assert retry["verified"] == review["verified"] + retry["wrong_to_verified"]
    assert retry["verified_to_wrong"] == 3
    assert retry["wrong"] - retry["verified_to_wrong"] == 36
    assert writer["wrong"] - retry["wrong_to_verified"] - 36 == 50
    assert writer["verified"] - retry["retained_verified"] - retry["verified_to_wrong"] == 32
    assert retry["withheld_or_timeout"] == writer["withheld_or_timeout"] + 50 + 32
    assert rows["at_least_one"]["wrong"] == 1
    assert rows["agreement"]["wrong"] == 0
