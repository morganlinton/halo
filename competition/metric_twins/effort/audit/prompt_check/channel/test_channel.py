from .predict import START, USER, visible
from .score import prompts


def test_recipient():
    prefix = " to=self<|message|>private<|eom|>"
    assert visible(prefix + START + USER + "SELECT 1<|eot|>", False) == ("SELECT 1", True, True)
    assert visible(prefix, False) == ("", True, False)
    assert visible(USER + "SELECT 2", False) == ("SELECT 2", False, True)
    assert visible("SELECT 3", True) == ("SELECT 3", False, True)
    assert len(prompts()) == 64
