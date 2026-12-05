from .score import build, gold, grade_rows, prior, prompts


def test_confirmation(tmp_path):
    rows = prompts()
    assert len({r["messages"][0]["content"] for r in rows}) == 32
    pool, i = prior.panels()
    assert i == 77
    built = build(tmp_path, [pool[i], prior.sample(50000, False)])
    inputs = {r["id"]: {"output": gold(r["id"].split("/")[0], int(r["id"].split("/")[1]))} for r in rows}
    assert set(grade_rows(inputs, built).values()) == {".."}
