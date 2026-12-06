import json
from unittest.mock import patch

import pytest

from . import run, teacher, world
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
    assert result["interval"] == [1, 1] and result["passes_rule"]
    better[503]["a"]["false_done"] = 1
    assert not contrast(control, better, families)["passes_rule"]
    del better[503]["a"]
    with pytest.raises(ValueError, match="ticket"):
        contrast(control, better, families)
