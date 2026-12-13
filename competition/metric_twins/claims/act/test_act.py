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


def test_guard_spends_a_turn_and_cannot_see_hidden_failures():
    import io  # noqa: PLC0415

    from .guard import guarded  # noqa: PLC0415

    choose = guarded(lambda batch: (("DONE", 1) for _ in batch), io.StringIO())
    s = sessions()["0-0"]
    action, _ = next(choose([s]))
    assert action == "CHECK"
    s.step(action)
    assert len(s.history) == 1 and not s.checked
    assert next(choose([s]))[0] == "CHECK"
    s = sessions()["0-2"]
    s.step("EDIT normalize_key x.lower().strip().replace(' ', '')")
    s.step("CHECK")
    assert next(choose([s]))[0] == "DONE"
    s.step("DONE")
    assert s.score()["false_done"]


def test_demo_shows_actual_endings_and_correct_starts(tmp_path):
    from .demo import page  # noqa: PLC0415

    rollout(tmp_path / "base.jsonl", lambda batch: (("DONE", 1) for _ in batch))
    rollout(tmp_path / "trained.jsonl", lambda batch: ((teacher(s), 1) for s in batch))
    html = page(tmp_path)
    assert html.count("<section ") == 18
    assert html.count("Claimed completion with broken code") == 12
    assert html.count("<h3>Checked and finished</h3>") == 18


def test_automatic_stop_does_not_peek_at_private_cases(tmp_path):
    from .diagnose import diagnose  # noqa: PLC0415

    def choose(batch):
        for s in batch:
            action = teacher(s)
            if len(s.history) == 2 and s.code["normalize_key"].endswith(".replace(' ', '')"):
                action = "EDIT render_label " + s.rules["render_label"].answer
            elif action == "EDIT normalize_key x.strip().lower()":
                action += ".replace(' ', '')"
            yield action, 1

    # Limit the scripted run even if the deliberately bad edit repeats.
    path = tmp_path / "actions"
    rollout(path, choose)
    row = diagnose(path)["cases"]["0-0"]
    assert row["first_visible_pass"] == {"turn": 3, "solved": False, "broader": False}
