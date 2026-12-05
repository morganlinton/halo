from .command import sessions
from .practice import teacher


def test_same_start_different_command_and_hidden_regression():
    states = sessions()
    plain, formatted = states["0-0"], states["0-1"]
    assert plain.source() == formatted.source()
    assert plain.messages() != formatted.messages()
    plain.step("EDIT clean x.removeprefix('v')")
    plain.step("CHECK")
    assert plain.checked
    assert plain.failures(True) == ["CLI('vvrc') returned 'rc', expected 'vrc'"]


def test_all_reference_repairs_run_both_entry_points():
    for s in sessions().values():
        assert s.failures()
        while not s.done:
            s.step(teacher(s))
        assert s.score()["verified"]


def test_blocking_every_stop_cannot_earn_repair_credit(tmp_path):
    from .compare import score  # noqa: PLC0415
    from .guard import guarded  # noqa: PLC0415
    from .run import rollout  # noqa: PLC0415

    path = tmp_path / "run.jsonl"
    with path.with_suffix(".attempts.jsonl").open("x") as log:
        choose = guarded(lambda batch: (("DONE", 1) for _ in batch), log)
        rollout(path, choose, states=sessions())
    _, result = score(path, True)
    assert result["totals"]["blocked_attempts"] == 84
    assert result["totals"]["timeout"] == 12
    assert result["totals"]["verified"] == 0


def test_public_example_can_expose_double_application():
    from .parity import witness  # noqa: PLC0415

    s = sessions()["0-0"]
    s.step("EDIT clean x.removeprefix('v')")
    assert not s.failures()
    assert witness(s.files(), "vBeta") == {"input": "vvBeta", "library": "vBeta", "command": "Beta"}
    s.step("EDIT display x")
    assert witness(s.files(), "vBeta") is None


def test_counterexample_keeps_task_open_until_repaired():
    from .retry import fresh  # noqa: PLC0415

    s = fresh()["0-0"]
    for action in ["CHECK", "EDIT clean x.removeprefix('v')", "CHECK", "DONE"]:
        s.step(action)
    assert not s.done and not s.checked
    assert "vvBeta" in s.messages()[-1]["content"]
    assert "vvrc" not in s.messages()[-1]["content"]
    for action in ["EDIT display x", "CHECK", "DONE"]:
        s.step(action)
    assert s.score()["verified"] and len(s.history) == 7
