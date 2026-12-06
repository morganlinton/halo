from collections import Counter

import pytest

from ..run import rollout
from .practice import lessons
from .score import report
from .tasks import sessions


def test_equal_targets_and_no_quiz_prompts():
    a, b = lessons(False), lessons(True)
    assert len(a) == len(b) == 216
    assert Counter(r["messages"][-1]["content"] for r in a) == Counter(r["messages"][-1]["content"] for r in b)
    prompts = {r["messages"][1]["content"] for r in a + b}
    assert not prompts.intersection(s.messages()[1]["content"] for s in sessions().values())


def test_one_visible_pass_can_hide_opposite_requirements():
    states = sessions()
    a, b = states["branch-1-0"], states["branch-1-1"]
    assert a.source() == b.source()
    for s in (a, b):
        s.step("EDIT clean x.removeprefix('origin/')")
        s.step("CHECK")
        assert s.checked
        s.step("TRY 'origin/origin/main'")
        assert "expected" not in s.history[-1][1]
    assert a.history == b.history and a.failures(True) and not b.failures(True)


def test_recovery_requires_agent_probe_and_verified_finish(tmp_path):
    def choose(batch):
        for s in batch:
            plan = ["CHECK", "EDIT clean " + s.spec.expression(), "CHECK", "TRY " + repr(s.spec.sample(4))]
            if s.twice != s.history_initial:
                plan.extend(["EDIT display " + s.rules["display"].answer, "CHECK"])
            yield (plan + ["DONE"])[len(s.history)], 1

    states = sessions()
    for s in states.values():
        s.history_initial = s.code["display"] != "x"
    path = tmp_path / "actions"
    rollout(path, choose, states=states)
    r = report(path)["slices"]
    assert r["all"]["verified"] == 40 and r["all"]["pairs"] == 20
    assert r["needs_wrapper"]["recovered"] == 20 and r["keep_wrapper"]["recovered"] == 0
    path.write_text("")
    with pytest.raises(ValueError, match="Incomplete"):
        report(path)


def test_blind_control_masks_recent_and_remembered_outputs():
    s = sessions()["branch-1-0"]
    s.step("TRY 'origin/origin/main'")
    assert "library=" in str(s.messages())
    s.blind = True
    assert "library=" not in str(s.messages())
    assert "Outputs withheld" in str(s.messages())
    assert "library=" in s.history[-1][1]


def test_dependency_twins_are_indistinguishable_until_a_probe():
    from .dependency import sessions as installed  # noqa: PLC0415

    states = installed()
    for k, a in states.items():
        if not k.endswith("-0"):
            continue
        b = states[k[:-1] + "1"]
        assert a.messages() == b.messages()
        assert a.files()["installed.py"] != b.files()["installed.py"]
        for s in (a, b):
            s.step("CHECK")
            assert s.checked
        assert a.messages() == b.messages()
        assert bool(a.failures(True)) != bool(b.failures(True))
        # Eight markers distinguish a second pass from a third for pairwise collapsing.
        for s in (a, b):
            s.step("TRY " + repr(s.spec.sample(8 if s.spec.kind == "collapse" else 3)))
        assert a.messages() != b.messages()
        a.blind = b.blind = True
        assert a.messages() == b.messages()
