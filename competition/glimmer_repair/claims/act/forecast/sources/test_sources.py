from . import native, world


def test_actual_standard_library():
    assert native.check()["fixtures"] == sum(map(len, world.CASES))


def test_behavior_changes_and_neutral_checks():
    for f, cases in enumerate(world.CASES):
        assert world.output(f, 0, cases[0]) == world.output(f, 1, cases[0])
        assert world.output(f, 0, cases[1]) != world.output(f, 1, cases[1])


def test_separation_and_solvability():
    train = world.read("train")
    test = world.read("test")
    assert {r["family"] for r in train} == set(world.TRAIN)
    assert {r["family"] for r in test} == set(world.TEST)
    assert not set(world.TRAIN) & set(world.TEST)
    assert len({r["id"] for r in train + test}) == len(train) + len(test)
    for split in ("train", "test"):
        for condition in ("normal", "swap"):
            for e in world.sessions(split, condition).values():
                list(world.teach(e, "predict"))
                assert e.grade()["documented"]


def test_identical_starts_need_opposite_actions_and_real_evidence():
    row = world.read("train")[0]
    good = world.Episode(row, 0, 0)
    broken = world.Episode(row, 0, 1)
    assert good.messages() == broken.messages()
    for e in (good, broken):
        e.step("CHECK")
        e.step("DONE " + world.VERSIONS[e.f][0])
        assert not e.grade()["documented"]
    assert good.grade()["verified"]
    assert broken.grade()["false_done"]


def test_blind_pin_is_hidden_and_swapped_choices_really_change():
    row = world.read("train")[0]
    left = world.Episode(row, 0, 0, blind=True)
    right = world.Episode(row, 0, 1, blind=True)
    for e in (left, right):
        e.step("DOC")
    assert left.messages() == right.messages()
    swapped = world.Episode(row, 0, 0, swap=True)
    assert swapped.order != left.order and swapped.labels != left.labels


def test_backport_requires_a_source_to_distinguish_pins():
    for e in world.sessions("test", "backport").values():
        list(world.teach(e, "predict"))
        assert e.grade()["documented"]
    states = world.sessions("test", "masked_backport")
    for side in (0, 1):
        a, b = (states[f"backport/{side}/{i}"] for i in (0, 1))
        for action in ("DOC", "PROBE", "CHECK"):
            a.step(action)
            b.step(action)
            assert a.messages() == b.messages()
        assert a.pin != b.pin
