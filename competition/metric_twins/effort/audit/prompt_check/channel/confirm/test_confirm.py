from pathlib import Path

from .boundary import render
from .score import build, gold, grade_rows, prior, prompts
from .sensitivity import decisions


def test_confirmation(tmp_path):
    rows = prompts()
    assert len({r["messages"][0]["content"] for r in rows}) == 32
    pool, i = prior.panels()
    assert i == 77
    built = build(tmp_path, [pool[i], prior.sample(50000, False)])
    inputs = {r["id"]: {"output": gold(r["id"].split("/")[0], int(r["id"].split("/")[1]))} for r in rows}
    assert set(grade_rows(inputs, built).values()) == {".."}


def test_example_sensitivity():
    marks = {"keep": "..", "numeric": ".x", "invalid": "e.", "both": "xx"}
    assert decisions(marks, [0]) == {"invalid", "both"}
    assert decisions(marks, [1]) == {"numeric", "both"}
    assert decisions(marks, [0, 1]) == {"invalid", "numeric", "both"}


def test_false_acceptance():
    page = render(Path(__file__).parent / "results")
    assert "0 / 1 → 0%" in page
    assert "6,208 / 8,128" in page
