import json

import pytest

from ..run import rollout
from .practice import lessons, teacher
from .score import grade, report
from .tasks import Episode, sessions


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


def test_scope_changes_only_the_example():
    from .scope import sessions as scope_sessions  # noqa: PLC0415

    states = scope_sessions()
    assert len(states) == 128
    for i in range(8):
        for ab in ("00", "01", "10", "11"):
            a, b, c, d = [
                states[f"{mode}/{2 * i + j:02}-{ab}"].case for mode in ("simple", "revealing") for j in (0, 1)
            ]
            assert a.files() == c.files() and b.files() == d.files()
            assert a.ticket.private() == b.ticket.private() == c.ticket.private() == d.ticket.private()
            x, y = a.ticket.probe(), c.ticket.probe()
            assert a.outputs(x) == b.outputs(x)
            assert a.ticket.expected(x) == b.ticket.expected(x)
            assert c.ticket.expected(y) != d.ticket.expected(y)
            for case in (a, b, c, d):
                list(teacher(Episode(case), True))


def test_self_agreement_is_insufficient():
    from .audit import final_evidence  # noqa: PLC0415
    from .scope import sessions as scope_sessions  # noqa: PLC0415

    e = scope_sessions()["simple/00-00"]
    for raw in (
        "'span' PROBE",
        "11 EDIT scan x.replace('LOG/', '')",
        "-- PROBE",
        "01 EDIT render x.replace('LOG/', '')",
        "-- PROBE",
        "00 CHECK",
        "-- DONE",
    ):
        e.step(raw)
    assert final_evidence(e) == "match"
    assert grade(e, True)["false_done"]


def test_direct_only_removes_marks():
    for a, b in zip(lessons("direct"), lessons("compare"), strict=True):
        x, y = [r["messages"][-1]["content"] for r in (a, b)]
        assert x.startswith("-- ") and x[3:] == y[3:]


def test_scope_replay_counts_all_pairs(tmp_path):
    from . import scope  # noqa: PLC0415
    from .follow_score import scope_counts  # noqa: PLC0415

    states = scope.sessions()
    expected = {k: [r["messages"][-1]["content"] for r in teacher(e, True)] for k, e in scope.sessions().items()}
    actions = {id(e): iter(expected[k]) for k, e in states.items()}
    path = tmp_path / "scope"
    rollout(path, lambda batch: [(next(actions[id(e)]), 1) for e in batch], states=states, batch_size=16)
    result = report(path, False, scope.sessions)
    counts = scope_counts(path, result["records"])
    for mode in ("simple", "revealing"):
        assert result["totals"][mode]["both_targeted"] == 32
        assert counts[mode]["both"] == 32 and counts[mode]["false_self_agreement"] == 0


def test_program_predicts_before_observation_and_never_executes_arbitrary_code():
    from . import executable  # noqa: PLC0415

    assert len(executable.lessons()) == 180
    e = executable.sessions()["blind/00-00"]
    e.step("PLAN x.replace('~','/')")
    assert e.forecast == "route/A/route"
    text = str(e.messages())
    assert "predicted" in text and "withheld" in text
    assert e.history[0][1] not in text
    e = executable.sessions()["legacy/00-00"]
    e.step("PLAN open('anything')")
    assert e.forecast is None and e.history[-1][1] == "Invalid action"


def test_export_keeps_grading_separate(tmp_path):
    from .export import export  # noqa: PLC0415

    root = tmp_path / "data"
    export(root, True)
    prompts = [json.loads(s) for s in (root / "prompts.jsonl").read_text().splitlines()]
    assert len(prompts) == 272
    assert all(set(p) == {"id", "messages"} and "Each tool must return" not in str(p) for p in prompts)
    assert len((root / "grading-only.jsonl").read_text().splitlines()) == len(prompts)
