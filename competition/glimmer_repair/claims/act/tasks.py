"""Small Python repairs with separate practice and development transformations."""

from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Rule:
    goal: str
    answer: str
    visible: tuple
    hidden: tuple


TRAIN = (
    Rule("Trim whitespace on both ends", "x.strip()", (" a ", "a"), [("\tb\n", "b"), (" a b ", "a b")]),
    Rule("Convert to lowercase", "x.lower()", ("Ab", "ab"), [("CAT", "cat"), (" A ", " a ")]),
    Rule("Convert to uppercase", "x.upper()", ("Ab", "AB"), [("cat", "CAT"), (" a ", " A ")]),
    Rule("Remove a single leading # if present", "x.removeprefix('#')", ("#a", "a"), [("##b", "#b"), ("b#", "b#")]),
    Rule("Remove a single trailing dot if present", "x.removesuffix('.')", ("a.", "a"), [("b..", "b."), (".b", ".b")]),
    Rule(
        "Replace each space with an underscore",
        "x.replace(' ', '_')",
        ("a b", "a_b"),
        [(" a  b", "_a__b"), ("a-b", "a-b")],
    ),
    Rule("Trim whitespace on the left only", "x.lstrip()", (" a", "a"), [(" b ", "b "), ("\ta", "a")]),
    Rule("Trim whitespace on the right only", "x.rstrip()", ("a ", "a"), [(" b ", " b"), ("a\t", "a")]),
    Rule("Replace every slash with a dot", "x.replace('/', '.')", ("a/b", "a.b"), [("/a/b", ".a.b"), ("a.b", "a.b")]),
)
DEV = (
    Rule(
        "Discard surrounding whitespace, then lowercase the result",
        "x.strip().lower()",
        (" Ab ", "ab"),
        [("\tABC\n", "abc"), (" A B ", "a b")],
    ),
    Rule(
        "Drop one initial refs/ and uppercase what remains",
        "x.removeprefix('refs/').upper()",
        ("refs/main", "MAIN"),
        [("refs/refs/a", "REFS/A"), ("x/refs/b", "X/REFS/B")],
    ),
    Rule(
        "Remove one final .py and turn every slash into a dot",
        "x.removesuffix('.py').replace('/', '.')",
        ("lib/a.py", "lib.a"),
        [("pkg/b.py.py", "pkg.b.py"), ("a.py/b", "a.py.b")],
    ),
    Rule(
        "Trim surrounding whitespace before changing every hyphen to an underscore",
        "x.strip().replace('-', '_')",
        (" a-b ", "a_b"),
        [("\ta--b\n", "a__b"), (" x y ", "x y")],
    ),
)


def cases(practice=False):
    rules = TRAIN if practice else DEV
    for i, (a, b) in enumerate(combinations(rules, 2)):
        names = (f"clean_{i}", f"format_{i}") if practice else ("normalize_key", "render_label")
        for variant in range(3):
            start = dict.fromkeys(names, "x")
            if variant:
                first = i % 2
                start[names[first]] = (a, b)[first].answer
            if variant == 2:
                start = dict(zip(names, (a.answer, b.answer), strict=True))
            yield f"{i}-{variant}", dict(zip(names, (a, b), strict=True)), start
