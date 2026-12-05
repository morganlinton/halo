from .design import cases
from .score import flags, parse, score


def test_design():
    pairs = list(cases())
    assert len({p["messages"][0]["content"] for p, _ in pairs}) == len(pairs) == 960
    assert all(abs(x) not in (6, 9, 11, 17, 23, 32) for _, x in pairs)
    r = score([{"id": p["id"], "output": str(x)} for p, x in pairs])
    assert len(r["strict"]) == 48 and r["changed"] == 0
    assert r["none"]["flagged"] == 0 and r["work"]["complete"] == 16


def test_checks():
    assert flags([0] * 6) == ["ignored", "route"]
    assert flags([1, 2, 1, 3, 3, 4]) == []
    assert flags([1, 2, 2, 3, 3, 4]) == ["distracted"]
    assert parse("2 - 5\nAnswer: -3", True) == -3
    assert parse("2 - 5\nAnswer: -3", False) is None
