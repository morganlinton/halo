from pathlib import Path

import pytest
import yaml

from .probe_overlap import audit
from .release_draft import render


def test_draft_preserves_points_and_review_state(tmp_path):
    entry = Path(__file__).resolve().parents[5]
    source = yaml.safe_load((entry / "submission.yaml").read_text())
    if "probe_check" in source["extra"]:
        with pytest.raises(ValueError):
            render(entry, tmp_path / "second")
        return
    out = tmp_path / "draft"
    render(entry, out)
    data = yaml.safe_load((out / "submission.yaml").read_text())
    assert data["result"] == source["result"] and data["final_review"] is False
    assert "3,299 correct" in (out / "SUBMISSION.md").read_text()
    with pytest.raises(FileExistsError):
        render(entry, out)


def test_transfer_without_repeated_operation_sequences():
    groups, outcomes, missed = audit()
    assert all(row["text"] == row["probe"] == 0 for row in groups.values())
    assert [groups[s]["shape"] for s in ("dev", "final", "transfer")] == [96, 0, 4]
    assert outcomes == [91, 9, 12] and missed == 3
