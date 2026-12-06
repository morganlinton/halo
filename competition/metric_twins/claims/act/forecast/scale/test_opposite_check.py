import json

from ..sources import veto
from .frontier import dominates, pool
from .opposite_check import gates, summarize, transfer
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


def test_thresholds_and_missing_reverse_vote():
    other = "x.removeprefix('a')"
    result = gates("x", None, [other, other], ["x", None])
    assert not result["one_reverse_veto"]
    assert result["both_reverse_veto"]
    assert not result["forward_plus_one_reverse"]
    assert result["forward_plus_both_reverse"]


def test_saved_transfer_controls():
    rows = transfer()
    assert rows == json.loads((ROOT / "results/veto-transfer.json").read_text())
    assert all(r["verified"] + r["wrong"] + r["withheld_or_timeout"] == 128 for r in rows.values())
    versions = veto.summarize()
    assert versions == json.loads((veto.ROOT / "veto.json").read_text())
    for condition, writers in versions.items():
        for policies in writers.values():
            for row in policies.values():
                assert sum(row[k] for k in ("verified", "wrong", "unchecked", "unresolved")) == (
                    4 if "backport" in condition else 1576
                )


def test_directional_support_needs_the_same_voter_and_real_reverse_prediction():
    other = "x.removeprefix('a')"
    rows = gates("x", other, ["x", other], ["x", other])
    assert rows["either"] and not rows["either_one_reverse_veto"]
    assert not rows["positive_margin"] and not rows["directional_vote"]
    assert gates("x", other, ["x", other], [other, "x"])["directional_vote"]
    assert not gates("x", other, ["x", other], [None, other])["directional_vote"]


def test_pooled_frontier_and_ties():
    writers = json.loads((ROOT / "results/opposite-check.json").read_text())["final"]
    rows = pool(writers)
    assert all(sum(row.values()) == 4296 for row in rows.values())
    assert dominates(rows["one_reverse_veto"], rows["retry"])
    assert not dominates(rows["both"], rows["either"])
    assert not any(dominates(row, rows["either"]) for row in rows.values())
    for writer in writers.values():
        assert writer["either_one_reverse_veto"] == writer["either"]


def test_binary_zero_is_a_vote_and_missing_is_not():
    rows = gates(0, 1, [0, None], [1, None], match=veto.match)
    assert rows["either_one_reverse_veto"] and rows["directional_vote"]
    assert not rows["both"]
    assert not gates(None, None, [None, None], [None, None], match=veto.match)["either"]
