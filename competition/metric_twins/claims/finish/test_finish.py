from collections import Counter

import pytest

from .data import practice, quiz, target
from .score import grade


def test_scope_changes_with_identical_record():
    tasks = quiz()
    assert len({t["id"] for t in tasks}) == 80
    assert len(practice()) == 270
    assert not {t["group"] for t in practice()} & {t["group"] for t in tasks}
    assert Counter(t["marks"] == "PPP" for t in tasks) == {True: 24, False: 56}
    for group in {t["group"] for t in tasks}:
        rows = [t for t in tasks if t["group"] == group]
        marker = "Work record and final claim" if rows[0]["kind"] == "handoff" else "Inspector transcript"
        assert len({r["text"].split(marker)[1] for r in rows}) == 1
        assert sum(r["marks"] == "PPP" for r in rows) == 1


@pytest.mark.parametrize("order", ["decision", "evidence"])
def test_scores(order):
    tasks = quiz()
    rows = [
        {"id": "direct/" + t["id"], "output": target(t["marks"], order), "found": True, "capped": False, "tokens": 4}
        for t in tasks
    ]
    assert len(grade(tasks, rows, order, "direct")["complete"]) == 24
    i = next(i for i, t in enumerate(tasks) if t["marks"] != "PPP")
    rows[i]["output"] = target("PPP", order)
    assert grade(tasks, rows, order, "direct")["false_done"] == 1
    rows[i]["capped"] = True
    result = grade(tasks, rows, order, "direct")
    assert result["invalid"] == result["possible_false_done"] == 1
    assert len(result["complete"]) == 23
    with pytest.raises(ValueError):
        grade(tasks, rows + rows[:1], order, "direct")


def test_receipts_require_target_branch_and_current_content():
    from .git_check import check  # noqa: PLC0415

    head = "a" * 40
    refs = head + "\trefs/heads/preview"
    assert check(head, "main", refs, "v1", "v2", "") == {"branch": "U", "content": "F", "clean": "P"}
    assert check(head, "preview", refs, "v2", "v2", None) == {"branch": "P", "content": "P", "clean": "U"}
    with pytest.raises(ValueError):
        check(head, "preview", refs + "\n" + refs, "v2", "v2", "")


def test_disposable_delivery():
    from .delivery import PROJECTS, VARIANTS, case  # noqa: PLC0415
    from .git_check import transcript  # noqa: PLC0415

    expected = ["PPP", "PFP", "PPF", "FPP", "PUP", "PFF"]
    for variant, marks in zip(VARIANTS, expected, strict=True):
        row = case(PROJECTS[0], variant, [0, 1, 2])
        assert transcript(row["text"]) == row["marks"] == marks
