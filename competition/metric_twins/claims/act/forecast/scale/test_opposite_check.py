import json

from .opposite_check import gates, summarize
from .world import ROOT


def test_reverse_veto_requires_two_semantic_matches():
    target = "x"
    equivalent = "x.replace('a','a')"
    other = "x.removeprefix('a')"
    forward = [other, other]
    result = gates(target, other, forward, [target, equivalent])
    assert not result["both_reverse_veto"]
    assert not result["forward_consensus_against_veto"]
    assert result["guided_collision_veto"]
    for absent in (other, None):
        assert gates(target, target, forward, [target, absent])["both_reverse_veto"]


def test_archived_opposite_controls():
    result = summarize()
    assert result == json.loads((ROOT / "results/opposite-check.json").read_text())
    for split, writers in result.items():
        for rows in writers.values():
            for row in rows.values():
                assert row["verified"] + row["wrong"] + row["withheld_or_timeout"] == (
                    1432 if split == "final" else 384
                )
                assert row["verified"] <= rows["retry"]["verified"]
                assert row["wrong"] <= rows["retry"]["wrong"]
