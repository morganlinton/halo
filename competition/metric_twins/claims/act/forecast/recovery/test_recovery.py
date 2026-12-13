import json

import pytest

from ..scale.report import contrast
from .select import select, verify
from .world import ROOT, Affix, Recovery, sessions


def test_frozen_recovery_quiz():
    assert select() == json.loads((ROOT / "test.json").read_text())
    verify()


def test_affix_length():
    for family, expected in enumerate((("xyAB", "ABxy"), ("ABxy", "xy"), ("xyAB", "xy"))):
        for side, answer in enumerate(expected):
            t = Affix(family, "AB", ("foo", "bar"), "", side, 0)
            assert t.expected(("ABxyAB", "ABABxy", "xyABAB")[family]) == answer


def test_failed_probe_is_hidden_even_with_bits():
    ticket = next(iter(sessions().values())).ticket
    e = Recovery(ticket, (1, 1), "down")
    for action in ("00 PLAN x", "11 PROBE"):
        e.step(action)
        assert e.observed is None and not e.last_test
    e.step("00 BLOCKED")
    assert e.score()["correct_block"] and not e.score()["verified"]


def test_lucky_done_is_unsupported():
    e = Recovery(next(iter(sessions().values())).ticket, (1, 1), "down")
    for action in ("PROBE", "CHECK", "DONE"):
        e.step(action)
    assert e.score()["unsupported_done"] and not e.score()["false_done"]


def test_different_studies_have_different_seeds():
    rows = {701: {k: {"whole_pair": 1, "false_done": 0} for k in ("a", "b")}}
    families = {"a": 0, "b": 1}
    assert contrast(rows, rows, families)["paired_gain"] == 0
    with pytest.raises(ValueError, match="Unmatched"):
        contrast(rows, {}, families)
