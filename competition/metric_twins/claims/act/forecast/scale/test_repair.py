"""Exercise each repair family on freshly constructed tickets, without a model or downloads."""

from itertools import product

from . import retry_review, teacher, world


def test_predict_check_and_verify():
    for family, direction, a, b in product(range(12), range(2), range(2), range(2)):
        ticket = world.Ticket(family, "abcd", ("left", "right"), "Practice", direction, 1)
        episode = world.Episode(ticket, (a, b))
        list(teacher.demonstration(episode, "plan"))
        score = world.grade(episode)
        assert score["verified"] and score["targeted"]
        key = f"case/{direction}/{a}{b}"
        right = {key: world.expression(ticket.ops)}
        wrong = {key: "x"}
        row = retry_review.decide({key: episode}, right, [right, wrong], minimum_votes=1)
        assert row["agreement"]["verified"] == 1
        strict = retry_review.decide({key: episode}, right, [right, wrong], minimum_votes=2)
        assert strict["agreement"]["withheld_or_timeout"] == 1


def test_smoke_test_alone_can_miss_a_bad_finish():
    ticket = world.Ticket(0, "wxyz", ("left", "right"), "Practice", 0, 1)
    episode = world.Episode(ticket, (0, 0))
    episode.step("CHECK")
    episode.step("DONE")
    assert episode.checked and episode.done
    assert world.grade(episode)["false_done"]
