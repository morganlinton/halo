import gzip
import json

import pytest

from . import coverage, drift
from .world import ROOT


def test_handoffs_and_timeout_recovery_reconcile():
    report = coverage.summarize()
    assert report == json.loads((ROOT / "results/coverage.json").read_text())
    for row in report["groups"].values():
        for suffix, baseline in (("verified", "verified"), ("wrong", "wrong")):
            assert row["extended_" + suffix] == row[baseline] + row["extension_" + suffix]
        assert sum(row["extension_" + k] for k in ("verified", "wrong", "unresolved")) == row["timeout"]
        assert row["retry_offered"] == row["retry_added_verified"] + row["retry_added_wrong"] + row["retry_unresolved"]
    pooled = report["groups"]["all"]
    for order in report["orders"].values():
        assert order["first_calls"] - order["second_calls"] + order["added_verified"] + order["added_wrong"] == (
            pooled["verified"] + pooled["wrong"]
        )


def test_prefix_gap_persists_at_recorded_precision():
    report = drift.summarize()
    differences = report["different_steps"]
    assert report["data_match"] and report["config_match"]
    assert differences["loss"] == differences["grad_norm"] == list(range(3, 21))
    for field in ("learning_rate", "num_attended_tokens_seen", "num_unmasked_output_tokens_seen"):
        assert not differences[field]


def test_truncated_rollout_cannot_count_as_abstentions(tmp_path):
    path = tmp_path / "empty.jsonl.gz"
    path.write_bytes(gzip.compress(b""))
    with pytest.raises(ValueError, match="Incomplete"):
        coverage.complete(path)


def test_results_log_matches_replay():
    report = json.loads((ROOT / "results/coverage.json").read_text())
    ledger = (ROOT.parent / "COVERAGE.md").read_text()
    groups = report["groups"]
    all_rows = groups["all"]
    for prefix in ("writer_", "retry_", "", "both_", "extended_", "no_votes_", "direct_"):
        last = "withheld_or_timeout" if prefix in ("writer_", "retry_", "") else "unresolved"
        scores = [all_rows[prefix + field] for field in ("verified", "wrong", last)]
        assert sum(scores) == all_rows["attempts"]
        assert "| " + " | ".join(map(str, scores)) + " |" in ledger.replace("**", "")
    for family in range(7, 12):
        row = groups[f"family {family}"]
        values = [
            row["attempts"],
            row["timeout"],
            row["retry_unresolved"],
            row["blocked_verified"] + row["blocked_wrong"],
            row["withheld_or_timeout"],
        ]
        assert "| " + " | ".join(map(str, values)) + " |" in ledger
