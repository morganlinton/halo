from .offset import sessions
from .witness import shortest


def test_same_prompt_different_repairs():
    states = sessions(True)
    assert len(states) == 64
    for k, e in states.items():
        if not k.startswith("plain/"):
            continue
        other = states[k.replace("plain/", "tripled/")]
        assert e.messages() == other.messages()
        t = e.case.ticket
        for tool, active in zip(("scan", "render"), e.case.installed, strict=True):
            if active:
                continue
            e.case.code[tool] = other.case.code[tool] = t.expression()
            assert not other.case.solved()
            repair = f"x.replace({t.marker * 3!r}, {t.target!r})"
            other.case.code[tool] = repair
            assert shortest((other.case.helper_expr(False), repair), t.expression()) is None
        assert e.case.solved() and other.case.solved()
