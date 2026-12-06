import json

import pytest

from .risk import WRITERS, pair_interval, summarize
from .world import ROOT


def test_exact_pair_interval_handles_zero_and_symmetry():
    assert pair_interval(0, 179) == pytest.approx([0, 1 - 0.025 ** (1 / 179)])
    low, high = pair_interval(1, 179)
    assert 0 < low < 1 / 179 < high
    assert pair_interval(178, 179) == pytest.approx([1 - high, 1 - low])


def test_replay_preserves_shared_failure_and_unresolved_accounting():
    study = summarize()
    assert study == json.loads((ROOT / "results/risk.json").read_text())
    assert [r["seed"] for r in study["failures"]] == [503, 593]
    assert {r["key"] for r in study["failures"]} == {"96fc3131b4e731/0/00"}
    assert all(r["voters"] == [547] for r in study["failures"])
    assert study["intervals"]["pooled"]["either_affected_pairs"] == 1
    for writer in WRITERS:
        rows = study["families"][writer].values()
        for r in rows:
            assert r["unresolved"] == r["writer_timeout"] + r["review_unresolved"] + r["vote_withheld"]
            assert r["retry_unresolved"] + r["vote_withheld"] == r["unresolved"]
        for policy in ("retry", "either"):
            prefix = "retry_" if policy == "retry" else ""
            verified, wrong, unresolved = (
                sum(r[prefix + k] for r in rows) for k in ("verified", "wrong", "unresolved")
            )
            rates = study["intervals"][writer]
            assert rates[policy + "_all"] == wrong / (verified + wrong + unresolved)
            assert rates[policy + "_claims"] == wrong / (verified + wrong)
