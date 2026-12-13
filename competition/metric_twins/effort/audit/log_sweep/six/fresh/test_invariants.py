from .design import DDL, panels, reference_sql
from .invariants import COST, COUNT, agrees, inspect, values


def test_known_good():
    pool, best = panels()
    for layout in DDL:
        for n in range(16):
            unit = "count" if n in COUNT else "cost" if n in COST else "rate"
            for i in (0, best):
                assert not inspect(layout, pool[i], reference_sql(layout, n), unit)["failed"]


def test_known_bad():
    rows = panels()[0][0]
    wrong = (
        "SELECT engine,effort,COUNT(*) FROM traces WHERE space='zephyr-1' AND outcome='green' GROUP BY engine,effort"
    )
    assert "shape" in inspect("receipt", rows, wrong, "count")["failed"]
    constant = "SELECT engine,effort,1 FROM traces WHERE space='zephyr-1' GROUP BY engine,effort"
    assert inspect("receipt", rows, constant, "count")["failed"] == ["issues"]
    assert values(rows, {"columns": 3, "rows": [["Finch", "low", 1]] * 2}) is None


def test_rounding():
    k = ("x", "y")
    assert agrees("prices", "cost", {k: 0.3333}, {k: 1})
    assert not agrees("prices", "cost", {k: 0.3333}, {k: 1.001})
    assert not agrees("prices", "cost", {k: None}, {k: 0})
