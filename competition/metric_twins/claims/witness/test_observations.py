from collections import Counter

from .data import build
from .score import score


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
