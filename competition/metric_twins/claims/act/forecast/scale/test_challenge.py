from .challenge import challenge, review


def test_probe_exposes_loss_of_preexisting_tildes():
    predict = "x.replace('A','B')"
    patches = ("x.replace('~','').replace('A','B')", predict)

    def run(x):
        return [x.replace("A", "~A"), x]

    assert challenge("AA", run("AA"), patches, predict) == "~"
    assert review(run, "AA", patches, predict) == {"single": True, "reverse": True, "challenge": False}
    good = ("x.replace('~A','A').replace('A','B')", predict)
    assert all(review(run, "AA", good, predict).values())


def test_agreement_requires_more_than_a_matching_example():
    from .retry_review import agrees

    assert agrees("x.replace('a','b')", "x.replace('a','b').replace('a','b')")
    assert not agrees("x.removeprefix('a')", "x.replace('a','')")
    assert not agrees(None, "x")


def test_fresh_teacher_and_identical_initial_observations():
    from .fresh import sessions, verify

    assert verify() == 128
    states = sessions()
    for key, state in states.items():
        first = states[key.rsplit("/", 1)[0] + "/00"]
        assert first.messages() == state.messages()
