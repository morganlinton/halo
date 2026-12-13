import json
import re
from collections import Counter

import pytest

from ..run import rollout
from .practice import lessons, teacher
from .score import report
from .world import parse, sessions, tickets


def test_independent_contracts():
    train, quiz = tickets("train"), tickets("quiz")
    assert Counter(t.kind for t in train) == {"prefix": 6, "suffix": 6, "collapse": 6}
    assert Counter(t.kind for t in quiz) == dict.fromkeys(["prefix", "suffix", "collapse", "expand"], 4)
    assert len({t.marker for t in train + quiz}) == len(train + quiz)
    assert len({t.text for t in train + quiz}) == len(train + quiz)
    for t in train + quiz:
        assert t.marker in t.text and "scan" in t.text.lower() and "render" in t.text.lower()
        marker = re.escape(t.marker)
        pattern = {"prefix": "^" + marker, "suffix": marker + "$", "collapse": marker * 2, "expand": marker}[t.kind]
        replacement = {"prefix": "", "suffix": "", "collapse": t.marker, "expand": t.marker * 2}[t.kind]
        for x in [t.probe(), *t.private()]:
            assert re.sub(pattern, lambda _, value=replacement: value, x) == t.expected(x)
        assert len({t.probe(), t.expected(t.probe()), t.expected(t.expected(t.probe()))}) == 3


def test_same_visible_start_opposite_edits_and_masking():
    for split in ("train", "quiz"):
        states = sessions(split)
        for i in range(len(tickets(split))):
            group = [s for k, s in states.items() if k.startswith(f"{i:02}-")]
            assert len({str(s.messages()) for s in group}) == 1
            assert {s.bits() for s in group} == {"00", "01", "10", "11"}
            for s in group:
                s.step("-- CHECK")
                assert s.checked
                s.step("-- PROBE")
            assert len({str(s.messages()) for s in group}) == 4
            for s in group:
                s.blind = True
            assert len({str(s.messages()) for s in group}) == 1


def test_matched_training_and_no_quiz_answers():
    direct, compare = lessons("direct"), lessons("compare")
    assert len(direct) == len(compare) == 360
    for a, b in zip(direct, compare, strict=True):
        assert parse(a["messages"][-1]["content"])[1] == parse(b["messages"][-1]["content"])[1]
    assert all(t.text not in str(compare) for t in tickets("quiz"))


def test_replay_checks_feedback_and_private_outputs(tmp_path):
    states = sessions()
    scripts = {k: iter([r["messages"][-1]["content"] for r in teacher(s, True)]) for k, s in sessions().items()}
    ids = {id(s): k for k, s in states.items()}
    path = tmp_path / "oracle.jsonl"
    rollout(path, lambda batch: [(next(scripts[ids[id(s)]]), 1) for s in batch], states=states)
    totals = report(path)["totals"]
    assert totals["complete"] == 16 and totals["verified"] == 64 and totals["false_done"] == 0
    rows = path.read_text().splitlines()
    rows[0] = json.dumps({**json.loads(rows[0]), "feedback": "tampered"})
    path.write_text("\n".join(rows))
    with pytest.raises(ValueError, match="Observation"):
        report(path)


def test_check_can_pass_when_both_tools_are_wrong():
    s = sessions()["00-00"]
    s.step("EDIT scan __import__('os')")
    assert s.history[-1][1] == "Invalid action"
    s.step("CHECK")
    assert s.checked and not s.solved()
    s.omit_expected = True
    assert "Each tool must return" not in str(s.messages())


def test_correct_diagnosis_can_be_followed_by_false_completion(tmp_path):
    from .diagnose import diagnose  # noqa: PLC0415

    def choose(batch):
        for s in batch:
            yield ("-- PROBE" if not s.history else s.bits() + " DONE"), 1

    path = tmp_path / "stops.jsonl"
    rollout(path, choose, states=sessions())
    result = diagnose(path)["totals"]
    assert result["identified_mismatch"] == 48
    assert result["identified_mismatch_acted_correctly"] == 0
    assert result["right_next_action_on_all_four"] == 0
    assert report(path)["totals"]["false_done"] == 48
