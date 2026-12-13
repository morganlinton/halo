from .design import data, edit, requests


def test_changes():
    q = data.GUIDE + "\n10 and 6"
    changed = edit(q, "renumber")
    assert "costs 19" in changed and "passes for 8" in changed and "spend is 27" in changed
    assert "extra bill is 8" in changed and changed.endswith("10 and 6")
    assert "Example:" not in edit(q, "plain")
    rows = requests()
    assert len(rows) == len({r["id"] for r in rows}) == 1336
    assert "exactly three columns" in rows[0]["messages"][0]["content"]
