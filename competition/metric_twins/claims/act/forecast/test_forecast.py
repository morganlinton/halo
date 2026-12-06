import json

import pytest

from ..run import rollout
from .practice import lessons, teacher
from .score import grade, report
from .tasks import sessions


def test_matched():
    a, b = map(lessons, ("compare", "predict"))
    assert len(a) == len(b) == 180
    for left, right in zip(a, b, strict=True):
        x, y = [r["messages"][-1]["content"] for r in (left, right)]
        assert x == y or (x == "-- PROBE" and y.endswith(" PROBE"))
    assert all(e.case.ticket.text not in str(a) for e in sessions().values())


def test_no_oracle_and_reversal():
    states = sessions()
    assert len(states) == 144
    for i in range(4):
        for ab in ("00", "01", "10", "11"):
            a, b = [states[f"reverse/{2 * i + d:02}-{ab}"] for d in (0, 1)]
            assert a.case.files() == b.case.files()
            assert a.case.bits() != b.case.bits()
            for e in (a, b):
                assert "Each tool must return" not in str(e.messages())
                e.step("'wrong' PROBE")
                assert "'wrong' PROBE" in str(e.messages())
                assert not e.done
            assert a.history == b.history
    blind = states["blind/00-00"]
    blind.step("-- PROBE")
    assert "withheld" in str(blind.messages()) and blind.history[-1][1] not in str(blind.messages())


def test_teacher_and_tampering(tmp_path):
    states = sessions()
    expected = {k: [r["messages"][-1]["content"] for r in teacher(e, True)] for k, e in sessions().items()}
    actions = {id(e): iter(expected[k]) for k, e in states.items()}
    p = tmp_path / "trace"
    rollout(p, lambda batch: [(next(actions[id(e)]), 1) for e in batch], states=states, batch_size=16)
    r = report(p, independent=True)["totals"]
    assert r["reverse"]["both_targeted"] == 16 and r["legacy"]["supported"] == 64
    assert r["blind"]["supported"] == 0 and r["delete"]["supported"] == 16
    lines = p.read_text().splitlines()
    lines[0] = json.dumps({**json.loads(lines[0]), "feedback": "tampered"})
    p.write_text("\n".join(lines))
    with pytest.raises(ValueError, match="Feedback"):
        report(p, False)


def test_no_stop_veto_or_prediction_credit_for_guess():
    e = sessions()["legacy/00-00"]
    for raw in ("'wrong' PROBE", "00 CHECK", "-- DONE"):
        e.step(raw)
    r = grade(e, False)
    assert r["false_done"] and r["wrong_prediction_done"] and not r["supported"]
