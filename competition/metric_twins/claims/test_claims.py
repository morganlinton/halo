import pytest

from . import catch
from .audit_receipts import audit, unique
from .check_receipts import parse
from .holdout import CASES, group, judge
from .lessons import practice
from .live import execute, verdict
from .probe import LABELS, probe
from .report import binary, compare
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


def test_promotion_requires_real_errors():
    base = {
        "requests": 72,
        "correct": 60,
        "invalid": 10,
        "false_approval": 3,
        "missed_approval": 2,
        "complete": list("abc"),
    }
    trained = {**base, "correct": 68, "invalid": 0, "false_approval": 0, "complete": list("abcdefg")}
    a = dict.fromkeys(("free", "direct"), base)
    b = dict.fromkeys(("free", "direct"), trained)
    assert not compare(a, b)["meets_rule"]
    base["invalid"] = 0
    assert compare(a, b)["meets_rule"]


def test_green_pairs():
    tasks = catch.development()
    assert len(tasks) == 24
    rows = [
        {"id": "direct/" + r["id"], "output": "CAUGHT", "found": True, "capped": False, "tokens": 3} for r in tasks
    ]
    result = binary(tasks, rows, "direct")
    assert result["correct"] == 12 and result["false_approval"] == 12 and not result["complete"]


def test_structured_receipts():
    claim = {"build": "new", "bundle": "approved", "platform": "linux", "test": "case", "expected": "pass"}
    event = {k: v for k, v in claim.items() if k != "expected"}
    passed = {**event, "id": "1", "result": "pass"}
    failed = {**event, "id": "2", "result": "fail"}
    skip = {**event, "id": "3", "result": "skip"}
    assert audit([claim], [passed, skip])["verdict"] == "VERIFIED"
    assert audit([claim], [passed, failed])["verdict"] == "REFUTED"
    assert audit([claim], [{**passed, "bundle": "changed"}, skip])["verdict"] == "UNPROVEN"
    assert audit([claim, {**claim, "test": "absent"}], [failed])["verdict"] == "REFUTED"
    for claims, events in [([], []), ([claim], [passed, passed]), ([claim], [{**passed, "result": "unknown"}])]:
        with pytest.raises(ValueError):
            audit(claims, events)
    with pytest.raises(ValueError):
        unique([("x", 1), ("x", 2)])
