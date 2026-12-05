import pytest

from .practice import lessons, teacher
from .run import replay, report, rollout, sessions
from .work import apply


def test_done_does_not_fix_anything():
    s = sessions()["0-1"]
    s.step("DONE")
    assert s.score()["false_done"] and not s.score()["solved"]


def test_stale_checks_and_hidden_failure():
    s = sessions()["0-2"]
    s.step("CHECK")
    assert s.checked
    s.step("EDIT normalize_key x.lower().strip().replace(' ', '')")
    assert not s.checked
    s.step("CHECK")
    assert s.checked
    assert "A B" not in str(s.messages())
    s.step("DONE")
    assert s.score()["false_done"]


def test_no_execution_escape():
    for expr in ("open('file')", "x.__class__", "x.replace('a',str(1))", "x.strip() or x", "x.strip(*[])"):
        with pytest.raises(ValueError):
            apply(expr, "x")


def test_closed_loop(tmp_path):
    assert len(lessons()) == 198
    path = tmp_path / "actions"
    states = rollout(path, lambda batch: ((teacher(s), 1) for s in batch))
    assert report(states)["all"]["verified"] == 18
    assert report(replay(path)) == report(states)
    path.write_text("")
    with pytest.raises(ValueError, match="Incomplete"):
        replay(path)


def test_timeout_is_distinct_from_false_claim(tmp_path):
    result = report(rollout(tmp_path / "actions", lambda batch: (("CHECK", 1) for _ in batch)))["all"]
    assert result["timeout"] == 18 and result["verified"] == result["false_done"] == 0


def test_exported_python_and_independent_specification():
    from .audit import execute  # noqa: PLC0415

    s = sessions()["0-2"]
    assert not execute(s)["mismatches"]
    s.step("EDIT normalize_key x.strip().lower().replace('/', '.')")
    assert s.score()["solved"]
    assert execute(s)["mismatches"] > 0
