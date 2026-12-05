from .predict import START, USER, visible
from .score import prompts


def test_recipient():
    prefix = " to=self<|message|>private<|eom|>"
    assert visible(prefix + START + USER + "SELECT 1<|eot|>", False) == ("SELECT 1", True, True)
    assert visible(prefix, False) == ("", True, False)
    assert visible(USER + "SELECT 2", False) == ("SELECT 2", False, True)
    assert visible("SELECT 3", True) == ("SELECT 3", False, True)
    assert len(prompts()) == 64


def test_retry_costs_and_losses():
    from .route import route  # noqa: PLC0415

    a, b = "split/8/0", "split/8/1"
    first = {a: ("correct", 2), b: ("wrong", 3)}
    long = {a: ("invalid", 20), b: ("correct", 30)}
    r = route(first, long, {a})
    assert r["lost"] == 1 and r["correct"] == 0 and r["tokens"] == 25
    assert r["random_correct"] == 1 and r["random_tokens"] == 30
    assert not r["promising"]
