from ...probe import write
from ..evidence.run import digest
from ..run import rollout
from . import adapt, transfer
from .audit import read
from .tasks import ROOT


def test_practice_is_matched_and_separate(tmp_path):
    held = {e.case.ticket.marker for e in adapt.held_out().values()}
    for arm in adapt.ARMS:
        assert held.isdisjoint(e.case.ticket.marker for e in adapt.practice(arm))
        rows = adapt.lessons(arm)
        assert len(rows) == 180
        path = tmp_path / arm
        write(path, rows)
        assert digest(path) == read(ROOT / "transfer-practice.json")[arm]["sha256"]


def test_observation_selects_patch():
    plan = "x.replace('!', '!!')"
    assert adapt.infer(plan, "A!", "A!!!") == "x.replace('!!!', '!!')"
    assert adapt.infer(plan, "A!", "A?") is None
    assert adapt.infer(plan, "A", "A") is None


def test_reference_policy_and_exact_replay(tmp_path):
    # Check feasibility with a supplied correct plan. No model has seen these cases.
    states = adapt.held_out()
    assert len(states) == 72
    actions = {}
    for key, e in states.items():
        rows = list(adapt.decisions(e, "PLAN " + e.case.ticket.expression()))
        actions[key] = iter(r["messages"][-1]["content"] for r in rows)
    fresh = adapt.held_out()
    by_object = {id(e): actions[k] for k, e in fresh.items()}

    def choose(batch):
        for e in batch:
            yield next(by_object[id(e)]), 1

    path = tmp_path / "teacher.jsonl"
    rollout(path, choose, states=fresh)
    result = transfer.score(path)["totals"]
    assert result == {"verified": 72, "false_stop": 0, "unresolved": 0, "timeout": 0, "all_four": 6}


def test_format_sensitivity_is_explicit():
    from .format_audit import normalize  # noqa: PLC0415

    raw = "PLAN return x.replace('!', '!!')\nPROBE"
    assert normalize(raw, "strict") == raw
    assert normalize(raw, "trim") == "PLAN x.replace('!', '!!')"
    assert normalize("PLAN replace(x, 'a', 'b')", "alias") == "PLAN x.replace('a', 'b')"
    assert normalize("PLAN replace(y, 'a', 'b')", "alias") == "PLAN replace(y, 'a', 'b')"


def test_split_can_reject_a_context_shortcut_but_cannot_prove_intent():
    from .format_audit import consistent  # noqa: PLC0415

    assert not consistent("x.replace('Z:', 'Z-')", "clock:Z:")
    assert consistent("x.replace(':', '-')", "clock:Z:")
    assert consistent("x", "clock:Z:")


def test_adjacent_probe_catches_a_repair_that_only_works_on_isolated_marks():
    from .challenge import mismatch, probes  # noqa: PLC0415

    def tools(xs):
        return [(x.replace("#", "###").replace("##", "#"), x.replace("#", "##")) for x in xs]

    plan = "x.replace('#', '##')"
    assert mismatch(plan, ["anchor#Z#"], tools) is None
    assert "##" in mismatch(plan, probes("anchor#Z#"), tools)["input"]


def test_shared_wrong_intent_survives_all_checks():
    from .challenge import mismatch, probes  # noqa: PLC0415
    from .format_audit import consistent  # noqa: PLC0415

    # The ticket requires removing a marker. Both the prediction and code double it.
    expr = "x.replace('7', '77')"
    x = "batch7"
    assert consistent(expr, x)
    assert mismatch(expr, probes(x), lambda xs: [(v.replace("7", "77"),) * 2 for v in xs]) is None
    assert x.replace("7", "77") != x.replace("7", "")


def test_rare_trigger_outside_probe_set_survives():
    from .challenge import mismatch, probes  # noqa: PLC0415

    def tools(xs):
        return [(v.replace("999", ""), v) for v in xs]

    assert mismatch("x", probes("batch9"), tools) is None
    assert mismatch("x", ["999"], tools) is not None


def test_demo_rejects_false_stop_and_checks_scripted_repair():
    from .demo import example  # noqa: PLC0415

    original, scripted = example()
    assert original.history[0] == scripted.history[0]
    assert original.done and scripted.done
    assert not original.case.solved() and scripted.case.solved()


def test_transfer_requires_repeated_gains_and_no_extra_false_stops():
    rows = {
        i: {a: {"all_four": int(a == "varied"), "false_stop": 0, "unresolved": 0} for a in adapt.ARMS}
        for i in range(3)
    }
    assert transfer.decision(rows)["passed"]
    rows[0]["varied"]["false_stop"] = 1
    assert not transfer.decision(rows)["passed"]
    rows[0]["varied"]["false_stop"] = 0
    rows[0]["ordinary"]["all_four"] = 3
    assert not transfer.decision(rows)["passed"]
