from .design import FOUR, SIX, history, patterns
from .score import summarize, w


def numbers(v):
    return [w.oracle(history("p", v), "p", i, j)[0][-1] for i in range(4) for j in range(2)]


def test_values():
    assert numbers(FOUR) == [2, 3, 3, 0, 5.6667, 4, 0.75, 1]
    assert numbers(SIX) == [1, 2, 2, 0, 20.5, 3.5, 0.3333, 0.6667]
    assert w.oracle(history("p", SIX, True), "p", 2, 0) == [["Finch", "high", None], ["Finch", "low", 20.5]]
    for n in range(1, 7):
        for v in patterns(n):
            assert len(history("p", v)) == n
            if n < 4 or (n < 6 and (0, 0) in v):
                assert None in numbers(v) or len(set(numbers(v))) < 7


def test_exclusions_and_losses():
    labels = [(str(n) + "/0", (), False, True) for n in (4, 6, 10)]
    r = summarize(
        [
            {"original": "wrong_result", "checks": ".xe."},
            {"original": "correct", "checks": "...x"},
            {"original": "invalid", "checks": ""},
        ],
        labels,
    )
    assert r["excluded"] == 1 and r["simple"]["missed"] == 1
    assert r["4"]["chosen"]["caught"] == r["6"]["chosen"]["errors"] == r["10"]["chosen"]["challenged"] == 1
