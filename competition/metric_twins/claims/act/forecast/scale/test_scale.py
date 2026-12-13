import json
from unittest.mock import patch

import pytest

from . import control, gate, review, run, teacher, world
from .report import contrast


def test_matched_data_and_two_passes(tmp_path):
    with patch.object(run, "train") as train:
        for arm in world.ARMS:
            run.fit(tmp_path / arm, arm, 503, 1)
            assert train.call_args.kwargs["expected_steps"] == world.load("training")[arm]["rows"] // 18
        run.fit(tmp_path / "double", "compare", 503, 2)
        assert train.call_args.kwargs["expected_steps"] == 466


def test_all_teachers_and_separation():
    seen = set()
    families = set()
    for split, expected in world.load("solvable").items():
        assert teacher.verify(split) == expected
        rows = world.load(split)
        group = {r["family"] for r in rows}
        assert not group & families
        families.update(group)
        for r in rows:
            assert r["id"] not in seen
            seen.add(r["id"])


def test_replay_and_no_edit_control(tmp_path):
    path = tmp_path / "actions.jsonl"
    with path.open("w") as stream:
        for key, e in world.sessions("dev").items():
            list(teacher.demonstration(e, "compare"))
            for action, feedback in e.history:
                stream.write(json.dumps({"id": key, "action": action, "feedback": feedback}) + "\n")
    result = run.score(path, "dev")["totals"]
    assert result["whole_pair"] == 48 and result["preserved"] == 96 and result["false_done"] == 0


def test_paired_decision_requires_safety_and_matched_tickets():
    families = {"a": 7, "b": 8}
    control = {s: {k: {"whole_pair": 0, "false_done": 0} for k in families} for s in world.SEEDS}
    better = {s: {k: {"whole_pair": 1, "false_done": 0} for k in families} for s in world.SEEDS}
    result = contrast(control, better, families)
    assert result["family_sign_flip_two_sided"] == 0.5
    assert result["interval"] == [1, 1] and result["passes_rule"]
    better[503]["a"]["false_done"] = 1
    assert not contrast(control, better, families)["passes_rule"]
    del better[503]["a"]
    with pytest.raises(ValueError, match="ticket"):
        contrast(control, better, families)


def test_external_review_counts_abstentions_and_false_alarms():
    e = next(iter(world.sessions("dev").values()))
    plan = world.expression(e.ticket.ops)
    list(teacher.demonstration(e, "compare"))
    clean = world.Episode(e.ticket, e.working)
    correct = [plan, *e.code, True]
    assert review.assess(clean, correct, plan)["reviewer_passed_correct"] == 1
    assert review.assess(clean, correct, "x")["reviewer_flagged_correct"] == 1
    assert review.assess(clean, [plan, "x", "x", True], plan)["reviewer_caught_wrong"] == 1
    assert review.assess(clean, correct, None)["missing_reviewer"] == 1
    assert review.parse(["x", "x", "open('file')", True]) is None


def test_controller_uses_prediction_and_public_output_only():
    for e in world.sessions("dev").values():
        plan = world.expression(e.ticket.ops)
        assert control.run(e, plan)["targeted"] == 1
    e = next(iter(world.sessions("dev").values()))
    assert control.run(e, None) == {"abstained": 1}
    assert control.run(e, "x")["false_done"] == 1


def test_agreement_can_pass_two_identical_mistakes():
    assert gate.decisions(["a", "a"], "a", "x.replace('a','b')") == {"agreement": True, "prediction": False}
    assert gate.decisions(["a", "b"], "a", "x") == {"agreement": False, "prediction": False}
    assert gate.decisions(["a", "a"], "a", None) == {"agreement": True, "prediction": False}
