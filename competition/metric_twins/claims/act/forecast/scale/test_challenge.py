from .challenge import challenge, review
from .finish_audit import distinct, opposite
from .fresh import sessions, verify
from .fresh_control import matched
from .retry_review import agrees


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
    assert agrees("x.replace('a','b')", "x.replace('a','b').replace('a','b')")
    assert not agrees("x.removeprefix('a')", "x.replace('a','')")
    assert not agrees(None, "x")


def test_fresh_teacher_and_identical_initial_observations():
    assert verify() == 128
    states = sessions()
    for key, state in states.items():
        first = states[key.rsplit("/", 1)[0] + "/00"]
        assert first.messages() == state.messages()


def test_random_control_keeps_installations_of_each_request_together():
    groups = {"a": (4, 3), "b": (2, 0), "c": (2, 1)}
    assert matched(groups, 4) == {"1": 1, "3": 1}


def test_reversal_requires_two_semantically_distinct_plans():
    key = "pair/0/01"
    assert opposite(key) == "pair/1/01"
    assert opposite(opposite(key)) == key
    assert not distinct("x", None)
    assert not distinct("x", "x.replace('a','a')")
    assert distinct("x.removeprefix('a')", "x.removesuffix('a')")
