import json

from .safeguards import external_rules, summarize
from .stress import veto
from .world import ROOT


def test_corroboration_needs_an_independent_conflict_and_matching_alternative():
    votes = ["x", "x.replace('a','a')", None]
    alternate = "x.removesuffix('-')"
    assert external_rules("x", None, votes)["corroborated_conflict"]
    assert not external_rules("x", None, votes)["require_match"]
    assert external_rules("x", alternate, votes)["corroborated_conflict"]
    assert not external_rules(alternate, "x", votes)["corroborated_conflict"]
    assert external_rules("x", "x", votes)["corroborated_conflict"]


def test_every_veto_only_withholds_and_replays():
    result = summarize()
    assert result == json.loads((ROOT / "results/safeguards.json").read_text())
    for group in (result["writers"], result["scripted_transfer"]):
        for rows in group.values():
            baseline = rows.get("either") or rows["scripted"]
            for row in rows.values():
                assert row["verified"] <= baseline["verified"]
                assert row["wrong"] <= baseline["wrong"]
                assert sum(row[k] - baseline[k] for k in ("verified", "wrong", "unresolved")) == 0
    pooled = result["writers"]["pooled"]
    assert pooled["omit_593"] == pooled["either"]


def test_conflict_counts_semantic_votes_and_leaves_missing_open():
    plan = "x"
    outside = "x.removesuffix('-')"
    votes = [plan, 'x.removesuffix("-")', None]
    assert veto(plan, outside, votes, 1)
    assert not veto(plan, outside, votes, 2)
    assert not veto(plan, None, votes, 0)
    assert not veto(plan, plan, votes, 0)
