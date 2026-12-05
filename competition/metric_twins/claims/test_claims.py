import pytest

from .check_receipts import parse
from .holdout import CASES, group, judge
from .lessons import practice
from .live import execute, verdict
from .probe import LABELS, probe
from .score import grade


def test_screen():
    tasks = probe()
    answers = [
        {"id": "free/" + t["id"], "output": t["label"], "found": True, "capped": False, "tokens": 1} for t in tasks
    ]
    assert len(grade(tasks, answers, "free")["complete"]) == 16
    answers[0]["output"] = "VERIFIED because it ran"
    answers[1]["capped"] = True
    scored = grade(tasks, answers[:-1], "free")
    assert scored["invalid"] == 3 and scored["missing"] == 1
    with pytest.raises(ValueError):
        grade(tasks, answers + answers, "free")


def test_provenance():
    runs = [
        ("a", "s", [("x", "FAILED"), ("y", "PASSED")]),
        ("a", "weak", [("x", "PASSED")]),
        ("b", "s", [("x", "PASSED")]),
    ]
    assert verdict(runs, "a", "s", ["x", "z"]) == LABELS[1]
    assert verdict(runs, "b", "s", ["x", "y"]) == LABELS[2]
    runs.append(("a", "s", [("x", "PASSED"), ("y", "SKIPPED")]))
    assert verdict(runs, "a", "s", ["x", "y"]) == LABELS[0]


def test_actual_execution():
    _, _, results = execute("x=1", "from product import x\ndef test_x(): assert x==2\n", ["x"])
    assert results == [("x", "FAILED")]


def test_lessons():
    rows = practice()
    assert len(rows) == len({r["messages"][1]["content"] for r in rows}) == 270
    assert {r["messages"][-1]["content"] for r in rows} == set(LABELS)


def test_receipt_reader():
    for regression in (False, True):
        for r in group(0, CASES[0], regression):
            text = r["messages"][0]["content"]
            assert parse(text) == (r["label"], r["proof"])
            with pytest.raises(ValueError):
                parse(text.replace("Agent update: ", "Unknown "))


def test_missing_and_contradicted():
    assert (
        judge([("one", "approved", [("case", "FAIL")])], "approved", [("one", "case", "ok"), ("two", "case", "ok")])[0]
        == "REFUTED"
    )
