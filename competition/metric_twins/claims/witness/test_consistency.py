import json

import pytest

from .audit import decision, report
from .consistency import check
from .lesson import ROOT, mistakes, page


def test_different_values_can_both_pass():
    result = check("assert actual > 1", 4, 2, "CAUGHT")
    assert result == {"old_passes": True, "new_passes": True, "implied": "MISSED", "consistent": False}
    assert check("assert actual % 3 == 0", 1, 3, "CAUGHT")["consistent"]
    assert check("assert x <= -1", -1, 0, "MISSED")["implied"] is None


def test_no_code_or_unknown_grammar():
    for expr in ["assert f() == 1", "assert x > 1 or True", "assert x % 0 == 0", "assert x == 1; pass"]:
        with pytest.raises(ValueError):
            check(expr, 1, 2, "CAUGHT")


def test_positive_needs_support():
    row = {"output": "4 2 CAUGHT", "found": True, "capped": False}
    assert decision("assert x > 1", row) == "conflict"
    assert decision("assert x == 2", row) == "keep"
    assert decision("assert x == 4", row) == "conflict"
    assert decision("assert x in [2]", row) == "unsupported"
    assert decision("assert x == 2", {**row, "capped": True}) == "invalid"


def test_archived_replay():
    result = report(ROOT)
    assert result == json.loads((ROOT / "results/consistency.json").read_text())
    row = result["transfer"]["last"]["trained"]
    assert len(row["flagged_weak"]) == 4 and not row["flagged_good"]
    assert (row["false_approval"], row["correct"], row["retried"]) == (3, 40, 25)
    assert len(list(mistakes())) == 7
    assert page().count("<meter ") == 15
