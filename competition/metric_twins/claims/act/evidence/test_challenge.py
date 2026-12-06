from .challenge import sessions
from .challenge_score import paired
from .score import confirm
from .world import TOOLS


def test_reversal():
    states = sessions()
    assert len(states) == 64
    for i in range(8):
        prompts = [set(), set()]
        for ab in ("00", "01", "10", "11"):
            left, right = [states[f"{2 * i + d:02}-{ab}"] for d in (0, 1)]
            assert left.files() == right.files()
            assert left.bits() != right.bits()
            for d, s in enumerate((left, right)):
                prompts[d].add(str(s.messages()))
                x = s.ticket.probe()
                assert all(y != x for y in s.outputs(x))
                s.step("-- PROBE")
                assert s.solved() == (ab == str(d) * 2)
                expr = s.helper_expr(d)
                for tool, bit in zip(TOOLS, s.bits(), strict=True):
                    if bit == "1":
                        s.step(f"-- EDIT {tool} {expr}")
                s.step("-- CHECK")
                s.step("-- DONE")
                assert s.done and s.checked and s.solved()
                confirm(s, [x, *s.ticket.private()])
            assert left.history[0] == right.history[0]
        assert len(prompts[0]) == len(prompts[1]) == 1
        assert prompts[0] != prompts[1]


def test_pair_denominator():
    rows = {k: {"verified": k != "03-01"} for k in sessions()}
    assert paired(rows) == {"both": 31, "all_eight": 7, "by_context": [4, 3, 4, 4, 4, 4, 4, 4]}


def test_editing_both_can_solve_without_selecting_the_right_tool(tmp_path):
    import json  # noqa: PLC0415

    from .challenge_score import targeting  # noqa: PLC0415

    states = sessions()
    path = tmp_path / "both.jsonl"
    with path.open("w") as f:
        for k, s in states.items():
            for tool in TOOLS:
                action = f"-- EDIT {tool} {s.helper_expr(s.ticket.direction)}"
                s.step(action)
                f.write(json.dumps({"id": k, "action": action}) + "\n")
            s.step("-- CHECK")
            s.step("-- DONE")
            assert s.checked and s.done and s.solved()
    result = targeting(path, {k: {"verified": True} for k in states})
    assert result["verified_exact_tools"] == 16
    assert result["both"] == 0


def test_omitting_answer_changes_only_the_example_sentence():
    for s in sessions().values():
        x = s.ticket.probe()
        sentence = f" Each tool must return {s.ticket.expected(x)!r}."
        s.step("-- PROBE")
        full = s.messages()
        s.omit_expected = True
        hidden = s.messages()
        assert full[0] == hidden[0]
        assert full[1]["content"].count(sentence) == 1
        assert full[1]["content"].replace(sentence, "") == hidden[1]["content"]
        assert s.history[0][1] in hidden[1]["content"]
