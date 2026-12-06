from itertools import product

import pytest

from ..work import apply
from .witness import Unsupported, shortest


def run(chain, x):
    for expr in chain:
        x = apply(expr, x)
    return x


def test_literal_witnesses():
    assert shortest(("x.replace('LOG/', '')",), "x.removeprefix('LOG/')") is not None
    assert shortest(("x.removeprefix('ab')",) * 2, "x.removeprefix('ab')") == "abab"
    assert shortest(("x.removesuffix('ab')",) * 2, "x.removesuffix('ab')") == "abab"
    assert shortest(("x.replace('aa','a')",), "x") == "aa"
    assert shortest(("x.replace('a','bb')", "x.replace('b','c')"), "x.replace('a','cc')") == "b"
    assert shortest(("x.replace('a','b')", "x.replace('b','a')"), "x.replace('b','a')") is None
    assert shortest(("x.removesuffix('')",), "x") is None
    with pytest.raises(Unsupported):
        shortest(("x.strip()",), "x")


def test_exhaustive_small_strings():
    ops = ["x", "x.removeprefix('ab')", "x.removesuffix('ba')", "x.replace('aa','b')", "x.replace('b','')"]
    words = ["".join(v) for n in range(6) for v in product("abA", repeat=n)]
    outputs = {chain: [run(chain, x) for x in words] for n in (1, 2) for chain in product(ops, repeat=n)}
    for chain in product(ops, repeat=2):
        for goal in ops:
            w = shortest(chain, goal)
            brute = next((x for x, a, b in zip(words, outputs[chain], outputs[(goal,)], strict=True) if a != b), None)
            if w is not None:
                assert run(chain, w) != apply(goal, w)
            if brute is not None:
                assert w is not None and len(w) == len(brute)
            else:
                assert w is None or len(w) > 5


def test_exact_audit_catches_an_unseen_failure():
    from .certify import inspect_case  # noqa: PLC0415
    from .scope import sessions  # noqa: PLC0415

    s = sessions()["simple/00-00"].case
    s.code.update(scan="x.removeprefix('LOG/')", render="x.removeprefix('LOG/')")
    assert inspect_case(s)["status"] == "equivalent"
    # All finite checks pass this deliberately spurious extra edit on a working helper.
    active = sessions()["simple/00-11"].case
    active.code["scan"] = "x.removeprefix('rare_marker')"
    assert active.solved()
    result = inspect_case(active)
    assert result["input"] == "rare_marker" and result["status"] == "different"
    active.code["scan"] = "x.strip()"
    assert inspect_case(active)["status"] == "unsupported"


def test_disagreement_is_confirmed_on_installed_code():
    from .disagreement import compare  # noqa: PLC0415

    first = dict.fromkeys(("scan", "render"), "x.removeprefix('LOG/')")
    second = dict.fromkeys(("scan", "render"), "x.replace('LOG/','')")

    def execute(code, normalize):
        return lambda x: tuple(apply(expr, normalize(x)) for expr in code.values())

    a, b = [execute(code, lambda x: x) for code in (first, second)]
    result = compare("LOG/span", first, second, a, b)
    assert result["flag"] == "extra" and result["first"] != result["second"]
    # A dependency can erase the difference before the wrappers receive their inputs.
    a, b = [execute(code, lambda x: x.replace("LOG/", "")) for code in (first, second)]
    assert compare("LOG/span", first, second, a, b) == {"flag": "none", "extra": True}


def test_second_pass_can_remove_a_newly_formed_marker():
    # One pass removes the inner marker and joins the outer fragments.
    op = "x.replace('LOG/', '')"
    w = shortest((op, op), op)
    assert len(w) == 8 and run((op,), w) == "LOG/" and run((op, op), w) == ""
    assert run((op,), "LLOG/OG/") == "LOG/"


def test_chained_plan_and_identity_removal():
    from .copy_control import simplify  # noqa: PLC0415

    expr = "x.replace('<p>', '[q]').replace('[q]', '[q]')"
    simple = "x.replace('<p>', '[q]')"
    assert shortest((expr,), simple) is None
    assert simplify(expr) == simple


def test_overlapping_literals_and_unicode_against_python():
    from .witness import feed, operation  # noqa: PLC0415

    chains = [
        ("x.removesuffix('aba')", "x.replace('aa','ba')"),
        ("x.replace('aba','')", "x.removeprefix('ab')"),
        ("x.removeprefix('aba')", "x.removesuffix('bab')"),
        ("x.replace('aa','aba')", "x.replace('bab','a')"),
        ("x.removesuffix('aa')", "x.removesuffix('aa')"),
    ]
    for chain in chains:
        ops = tuple(op for expr in chain for op in operation(expr))
        for n in range(8):
            for letters in product("abΩ", repeat=n):
                x = "".join(letters)
                state, out = feed(ops, ("",) * len(ops), x)
                actual = out + feed(ops, state, "", True)[1]
                assert actual == run(chain, x)
