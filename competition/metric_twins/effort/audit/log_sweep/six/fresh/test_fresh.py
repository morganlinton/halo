from .design import answers, panels, prompts, rank
from .score import summarize


def test_panel():
    rows, best = panels()
    assert len(rows) == 257 and len(prompts()) == 64
    assert len({p["messages"][0]["content"] for p in prompts()}) == 64
    assert all(len(v) == 10 for v in rows[:129])
    assert rank(rows[best]) == max(map(rank, rows[1:129]))
    for i in range(0, 16, 2):
        assert any(answers(v)[i] != answers(v)[i + 1] for v in rows[129:])


def test_denominators():
    checks = {"x/0/0": "." * 257, "x/0/1": "x" + "." * 256, "x/1/0": "." * 256 + "e", "x/1/1": "." + "x" * 256}
    s = summarize(checks, 1)
    assert (s["pairs"], s["correct"], s["wrong"], s["invalid"]) == (0, 2, 1, 1)
    assert s["original"]["alarms_on_passes"] == s["original"]["missed"] == s["chosen"]["caught"] == 1
