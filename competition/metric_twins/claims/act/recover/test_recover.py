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


def test_real_entry_points_and_independent_reference():
    from . import check_python as cp  # noqa: PLC0415
    from .dependency import sessions as installed  # noqa: PLC0415

    for s in [sessions()["indent-1-1"], installed()["tag-0-1"]]:
        files = tuple(sorted(s.files().items()))
        x = s.spec.sample(4)
        assert cp.execute(files, x) == s.outputs(x)
        assert cp.reference(s.spec, x, s.twice) == s.spec.expected(x, s.twice)
        assert cp.batch(files, (x,), hasattr(s, "active")) == [list(s.outputs(x))]


def test_first_difference_ignores_hidden_observations():
    from .dependency import sessions as installed  # noqa: PLC0415
    from .installed_score import first_difference  # noqa: PLC0415

    states = installed()
    a, b = states["tag-0-0"], states["tag-0-1"]
    for s in (a, b):
        s.step("TRY 'tag:tag:draft'")
    assert first_difference(a, b, False) == "TRY"
    assert first_difference(a, b, True) == "none"


def test_predeclared_rule_rejects_more_false_completions(tmp_path):
    import json  # noqa: PLC0415

    from .compare import compare  # noqa: PLC0415

    def save(arm, seed, verified, errors):
        row = {
            "slices": {"needs_wrapper": {"recovered": verified}, "all": {"verified": verified, "false_done": errors}},
            "records": {},
        }
        (tmp_path / f"{arm}-{seed}.json").write_text(json.dumps(row))

    for seed in (41, 73, 107):
        save("ordinary", seed, 1, 1)
        save("recovery", seed, 2 if seed != 107 else 0, 1)
    assert compare(tmp_path)["promising"]
    save("recovery", 107, 3, 2)
    assert not compare(tmp_path)["promising"]


def test_runtime_is_the_only_difference_before_opposite_decisions():
    from . import dependency, feedback, tasks  # noqa: PLC0415

    def targets(rows):
        return Counter("TRY" if (a := r["messages"][-1]["content"]).startswith("TRY ") else a for r in rows)

    assert targets(feedback.examples()) == targets(lessons(True))
    assert {s.token for s in feedback.FRESH}.isdisjoint(
        s.token for s in tasks.PRACTICE + tasks.QUIZ + dependency.PACKAGES
    )
    for cases in (feedback.sessions(), dependency.sessions(tasks.PRACTICE, unfinished=True, practice=True)):
        for k, a in cases.items():
            if not k.endswith("-0"):
                continue
            b = cases[k[:-1] + "1"]
            for action in [
                "CHECK",
                "EDIT clean " + a.spec.expression(),
                "CHECK",
                "TRY " + repr(a.spec.sample(8 if a.spec.kind == "collapse" else 3 if a.code["display"] != "x" else 2)),
            ]:
                assert a.messages() == b.messages()
                for s in (a, b):
                    s.step(action)
            assert a.checked and b.checked and a.messages() != b.messages()
            assert bool(a.failures(True)) != bool(b.failures(True))
            a.blind = b.blind = True
            assert a.messages() == b.messages()


def test_feedback_pairs_require_visible_evidence(tmp_path):
    from . import feedback  # noqa: PLC0415

    def choose(batch):
        for s in batch:
            actions = [
                "CHECK",
                "EDIT clean " + s.spec.expression(),
                "CHECK",
                "TRY " + repr(s.spec.sample(8 if s.spec.kind == "collapse" else 3)),
            ]
            if (
                s.code["display"] != s.rules["display"].answer
                or len(s.history) > 4
                and s.history[4][0].startswith("EDIT")
            ):
                actions.extend(["EDIT display " + s.rules["display"].answer, "CHECK"])
            yield actions[len(s.history)] if len(s.history) < len(actions) else "DONE", 1

    path = tmp_path / "oracle.jsonl"
    rollout(path, choose, states=feedback.sessions())
    totals = feedback.report(path)["totals"]
    assert (totals["pairs_after_try"], totals["observed_repairs"], totals["keep_verified"]) == (16, 16, 16)
    masked = tmp_path / "oracle-blind.jsonl"
    path.rename(masked)
    assert feedback.report(masked)["totals"]["pairs_after_try"] == 0


def test_removing_probe_advice_keeps_tools_and_observations():
    from .feedback import sessions as runtime  # noqa: PLC0415

    s = next(iter(runtime().values()))
    s.step("TRY 'patch'")
    before = s.messages()[-1]["content"]
    s.unprompted = True
    after = s.messages()[-1]["content"]
    for hint in ("use TRY with a repeated marker", "Test a discriminating input"):
        assert hint in before and hint not in after
    assert "TRY 'input'" in after and s.history[-1][1] in after and s.source() in after


def test_audit_counts_ignoring_a_visible_counterexample(tmp_path):
    from .stop_audit import audit  # noqa: PLC0415

    def choose(batch):
        for s in batch:
            actions = ["EDIT clean " + s.spec.expression(), "CHECK", "TRY " + repr(s.spec.sample(4)), "DONE"]
            yield actions[len(s.history)], 1

    path = tmp_path / "stopped.jsonl"
    rollout(path, choose, states=sessions())
    a = audit(path, sessions)
    assert a["exposed"] == a["immediate_done"] == 20
    assert a["verified_later"] == 0
    with pytest.raises(ValueError, match="withheld"):
        audit(tmp_path / "stopped-blind.jsonl", sessions)


def test_prediction_precedes_output_and_uses_no_private_answer(tmp_path):
    from . import expectation  # noqa: PLC0415

    def choose(batch):
        for s in batch:
            text = s.messages()[-1]["content"]
            if "JSON array" in text:
                assert "Current files" not in text and "CLI=" not in text
                yield '["a","a"]', 3
            elif "Your earlier prediction" in text:
                assert "CLI=" in text
                yield "DONE", 1
            else:
                yield "TRY 'a'", 1

    path = tmp_path / "predict-41.jsonl"
    expectation.play(path, "predict", choose)
    totals = expectation.report(path)["totals"]
    assert totals["correct"] == totals["predictions"] == 16
    assert totals["extra_tokens"] == 48
