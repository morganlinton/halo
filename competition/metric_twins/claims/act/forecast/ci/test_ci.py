import json

from ....probe import write
from ...evidence.run import digest
from .domain import practice, private, quiz
from .engine import Session, output
from .study import ARMS, ROOT, grade, lessons, rename, sessions


def test_all_contracts_and_reversals():
    assert len(sessions()) == 96
    for pair in [*practice(), *quiz(), *map(rename, quiz())]:
        left, right = pair.left, pair.right
        assert left.accepts(pair.probe) != right.accepts(pair.probe)
        assert left.accepts(pair.neutral) == right.accepts(pair.neutral)
        assert all(left.accepts(x) == right.accepts(x) for x in pair.alphabet)
        for rule in (left, right):
            assert all(output(rule.code, x) == rule.accepts(x) for x in private(pair.alphabet))


def test_matched_training(tmp_path):
    info = json.loads((ROOT / "training.json").read_text())
    for arm in ARMS:
        p = tmp_path / arm
        rows = lessons(arm)
        assert len(rows) == 180
        write(p, rows)
        assert digest(p) == info[arm]["sha256"]
    assert info["ordinary"]["tokens"] == info["distinguish"]["tokens"]


def test_weak_check_and_actual_recovery():
    p = quiz()[0]
    e = Session(p, p.left, p.right)
    for a in ("CHECK", "DONE"):
        e.step(a)
    assert e.checked and grade(e)["false_done"]
    e = Session(p, p.left, p.right)
    for a in ("TEST XO True", "PATCH 'X' in s[-2:]", "TEST XO True", "CHECK", "DONE"):
        e.step(a)
    assert grade(e)["recovered"]
    assert "Observed False" in e.messages()[-1]["content"]


def test_reject_unsupported_code_even_in_short_circuited_paths():
    for code in ("False and open('x')", "s.__class__", "len.__globals__", "s[99]", "[x for x in s]", "1//0"):
        assert output(code, "OK") is None


def test_hidden_request_gives_identical_observations():
    states = sessions()
    for i in range(8):
        for b in range(2):
            a, c = [states[f"hidden/{i:02}-{j}{b}"] for j in range(2)]
            for raw in ("TEST " + a.pair.probe + " True", "CHECK"):
                assert a.messages() == c.messages()
                a.step(raw)
                c.step(raw)
            assert a.messages() == c.messages()


def test_native_python_agrees_and_rejects_unchecked_source():
    import pytest  # noqa: PLC0415

    from .crosscheck import native  # noqa: PLC0415

    assert native("s[-1]=='X'", ("A", "X")) == [False, True]
    with pytest.raises(ValueError):
        native("False and open('x')", ("X",))
