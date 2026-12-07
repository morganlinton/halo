from pathlib import Path

import pytest
import yaml

from .probe_overlap import audit
from .release_draft import render


def test_draft_preserves_points_and_review_state(tmp_path):
    entry = Path(__file__).resolve().parents[5]
    source = yaml.safe_load((entry / "submission.yaml").read_text())
    out = tmp_path / "draft"
    if "probe_check" in source["extra"]:
        with pytest.raises(ValueError):
            render(entry, out)
        out = entry
    else:
        render(entry, out)
        with pytest.raises(FileExistsError):
            render(entry, out)
    data = yaml.safe_load((out / "submission.yaml").read_text())
    assert data["result"] == source["result"] and data["final_review"] == source["final_review"]
    brief = (out / "SUBMISSION.md").read_text()
    disclosures = data["extra"]["probe_check"] + data["extra"]["handoffs_and_refit"]
    for phrase in (
        "91 correct, nine wrong and 12 unresolved",
        "384 additional wrong finishes",
        "40/179",
        "$7.51–$7.66",
    ):
        assert phrase in brief and phrase in disclosures
    assert "3,299 correct" in brief and "3299/0/997" in disclosures


def test_transfer_without_repeated_operation_sequences():
    groups, outcomes, missed = audit()
    assert all(row["text"] == row["probe"] == 0 for row in groups.values())
    assert [groups[s]["shape"] for s in ("dev", "final", "transfer")] == [96, 0, 4]
    assert outcomes == [91, 9, 12] and missed == 3
