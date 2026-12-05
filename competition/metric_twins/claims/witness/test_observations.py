from collections import Counter

from .data import build
from .route import choose, relaxed
from .score import parse, score
from .transfer import quiz


def test_authored_programs():
    train, quiz = build(True), build(False)
    assert len(train) == 270 and len(quiz) == 40
    assert not {x["id"] for x in train} & {x["id"] for x in quiz}
    assert Counter(t["label"] for t in quiz) == {"MISSED": 20, "CAUGHT": 20}
    assert any(t["old"] != t["new"] and t["label"] == "MISSED" for t in quiz)


def test_evidence_required():
    quiz = build(False)
    predictions = [
        {
            "id": "direct/" + t["id"],
            "output": f"{t['old']} {t['new']} {t['label']}",
            "found": True,
            "capped": False,
            "tokens": 5,
        }
        for t in quiz
    ]
    assert len(score(quiz, predictions, "direct")["complete"]) == 20
    predictions[0]["output"] = "999 999 " + quiz[0]["label"]
    report = score(quiz, predictions, "direct")
    assert len(report["complete"]) == 19 and len(report["verdict_pairs"]) == 20
    assert report["right_verdict_wrong_values"] == 1
    predictions[0]["capped"] = True
    assert score(quiz, predictions, "direct")["invalid"] == 1


def test_no_reference_in_retry():
    first = {"id": "direct/x", "tokens": 4, "output": "Result: 3 4 CAUGHT", "found": True, "capped": False}
    fallback = {**first, "id": "free/x", "tokens": 120, "output": "1 2 CAUGHT"}
    assert choose(first, fallback)[1]
    assert not choose(relaxed(first), fallback)[1]
    for answer in ("1 1 CAUGHT", "3 4 MISSED", "bad"):
        chosen, retry = choose({**first, "output": answer}, fallback)
        assert retry and chosen["tokens"] == 124 and chosen["id"] == "direct/x"
    assert parse(relaxed({**first, "output": "1 2 CAUGHT, actually 2 2 MISSED"})) == (2, 2, "MISSED")


def test_transfer():
    tasks = quiz()
    assert len(tasks) == 48 and len({t["group"] for t in tasks}) == 24
    assert not {t["id"] for t in tasks} & {t["id"] for t in build(True) + build(False)}
