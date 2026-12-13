"""Run only local fixtures. Retrieved pages supply references and never execute."""

import bisect
import collections
import datetime
import decimal
import email.utils
import fnmatch
import fractions
import functools
import json
import math
import ntpath
import operator
import random
import re
import statistics
import string
import sys
import textwrap
import urllib.parse
import warnings
from pathlib import PurePosixPath, PureWindowsPath

# Each input reaches the same local wrapper on every interpreter. The first
# input is an ordinary control. Later inputs exercise related boundary cases.
CASES = {
    "datetime.time.fromisoformat": (
        lambda x: datetime.time.fromisoformat(x).isoformat(),
        ["12:00", "1200", "T134501", "09:15Z", "10,5", "112233.45"],
    ),
    "datetime.datetime.fromisoformat": (
        lambda x: datetime.datetime.fromisoformat(x).isoformat(),
        ["2020-01-01", "20200101", "2023-W01-2", "2020-01-01T00:00Z", "20230501T163000"],
    ),
    "datetime.date.isocalendar": (
        lambda x: getattr(datetime.date.fromisoformat(x).isocalendar(), "week", None),
        ["2020-01-01", "2021-01-01"],
    ),
    "datetime.datetime.strptime": (
        lambda x: datetime.datetime.strptime(x, "%Y-%m-%d").isoformat(),
        ["2020-02-29", "2020-2-9", "2000-01-01 "],
    ),
    "email.utils.parseaddr": (
        lambda x: email.utils.parseaddr(x),
        ["a@example.org", "a@example.org, b@example.org", "a@example.org)", "a@example.org <b@example.org>"],
    ),
    "urllib.parse.urlsplit": (
        lambda x: tuple(urllib.parse.urlsplit(x)),
        ["https://example.org/a", "\x00https://example.org", "  https://example.org", "https://ex\nample.org", "\t/a"],
    ),
    "urllib.parse.urlencode": (lambda x: urllib.parse.urlencode(x), [[("a", 1)], [("a", 0)], [("a", [])]]),
    "pathlib.PurePath.with_suffix": (
        lambda x: str(PurePosixPath(x[0]).with_suffix(x[1])),
        [("a.py", ".txt"), ("a", "."), ("a.", ""), ("a..", ""), ("b.c.", "."), (".a.", "")],
    ),
    "pathlib.PurePath.with_stem": (
        lambda x: str(PurePosixPath(x[0]).with_stem(x[1])),
        [("a.py", "z"), ("a.", "z"), ("a.b.", "q"), ("a.py", ""), (".a.", "z")],
    ),
    "pathlib.PurePath.stem": (lambda x: PurePosixPath(x).stem, ["a.py", "a.", "a.b.", "a..", "dir/.a.", "..cache."]),
    "pathlib.PurePath.suffixes": (
        lambda x: PurePosixPath(x).suffixes,
        ["a.py", "a.", "b.c.", "a..", "dir/.a.", "..cache.tar."],
    ),
    "pathlib.PurePath.relative_to": (
        lambda x: str(PurePosixPath(x[0]).relative_to(x[1], **x[2])),
        [
            ("a/b", "a", {}),
            ("a/b", "a/c", {"walk_up": True}),
            ("/x", "/a/b", {"walk_up": True}),
            ("a", "b", {"walk_up": True}),
            ("a/b", "a", {"walk_up": False}),
        ],
    ),
    "pathlib.PurePath.parents": (lambda x: str(PurePosixPath("/a/b/c").parents[x]), [0, -1, -2, -3, -4]),
    "pathlib.PurePath.match": (
        lambda x: PurePosixPath(x[0]).match(*x[1], **x[2]),
        [
            ("a.py", ["*.py"], {}),
            ("a.PY", ["*.py"], {"case_sensitive": False}),
            ("A", ["a"], {"case_sensitive": True}),
            ("a/b", ["a/"], {}),
            ("a/b", ["**"], {"case_sensitive": None}),
        ],
    ),
    "pathlib.PureWindowsPath.is_reserved": (
        lambda x: PureWindowsPath(x).is_reserved(),
        ["file.txt", "con ", "a:b:c", "foo.", "foo ", "NUL.txt", "COM¹.log", "aux:log"],
    ),
    "pathlib.PureWindowsPath.is_absolute": (
        lambda x: PureWindowsPath(x).is_absolute(),
        ["C:/a", "/a", "//server", "///server/share", "//server/share/dir"],
    ),
    "ntpath.isabs": (
        lambda x: ntpath.isabs(x),
        ["C:/a", "/root", "\\root", "/", "\\", "/a/b", "/workspace/generated/report.py", "\\artifacts\\log.txt"],
    ),
    "ntpath.normpath": (lambda x: ntpath.normpath(x), ["a/b", "///a/../b", "//a/b/../c", "//?/a/../b"]),
    "fnmatch.translate": (
        lambda x: bool(re.fullmatch(fnmatch.translate(x[0]), x[1])),
        [("*.py", "a.py"), ("[z-a]", "z"), ("[!z-a]", "b"), ("[a--b]", "a")],
    ),
    "re.split": (
        lambda x: re.split(x[0], x[1]),
        [(",", "a,b"), (r"\B", ""), (r"\z", "x"), (r"(?i:a)", "Aa"), ("a(?i)b", "AB")],
    ),
    "re.sub": (
        lambda x: re.sub(*x),
        [("a", "b", "a"), (r"\B", "!", ""), (r"\z", "!", "a"), ("(a)", r"\g<+1>", "a"), ("(b)", r"\g<١>", "b")],
    ),
    "re.findall": (
        lambda x: re.findall(x[0], x[1]),
        [("a", "aa"), (r"\B", ""), (r"\z", ""), ("a++a", "aaa"), ("(?>a+)a", "aaa"), ("x(?i)y", "xY")],
    ),
    "re.fullmatch": (
        lambda x: bool(re.fullmatch(*x)),
        [
            ("a", "a"),
            (r"\B", ""),
            (r"a\z", "a"),
            ("a*+a", "aa"),
            ("(?>a|ab)c", "abc"),
            ("x(?i)y", "xy"),
            ("[a&&b]", "&"),
        ],
    ),
    "string.Template.is_valid": (
        lambda x: string.Template(x[0]).is_valid() if x[1] else string.Template(x[0]).safe_substitute(a="ok"),
        [("$a", False), ("$a", True), ("$", True), ("$a$$", True), ("${a", True)],
    ),
    "string.Template.get_identifiers": (
        lambda x: string.Template(x[0]).get_identifiers() if x[1] else string.Template(x[0]).safe_substitute(a="ok"),
        [("$a", False), ("$a $b", True), ("$a $a", True), ("$$", True), ("$b $a", True)],
    ),
    "textwrap.dedent": (
        lambda x: textwrap.dedent(x),
        [
            "  a\n  b",
            "  a\n\u00a0\n  b",
            " a\n\v\n b",
            "  a\n\f\n  b",
            "  a\n\u2003\n  b",
            "  def run():\n \u00a0 \n    return 1",
        ],
    ),
    "str.isidentifier": (
        lambda x: x.isidentifier(),
        ["alpha", "\u1c89", "\ua7d0", "\u0870", "\u1c8a", "\U00011f02", "\U00010570"],
    ),
    "str.casefold": (lambda x: x.casefold(), ["A", "\u1c89", "\ua7d0", "\ua7cb", "\U00010570"]),
    "str.format": (lambda x: x.format(-0.01), ["{:.2f}", "{:z.1f}", "{:z.0f}", "{:08z}", "{:z.0%}", "{:.6_f}"]),
    "int.to_bytes": (
        lambda x: x[0].to_bytes(*x[1]).hex(),
        [(1, [1, "big"]), (1, []), (0, []), (256, []), (511, [2]), (42, [4])],
    ),
    "int.from_bytes": (
        lambda x: int.from_bytes(x[0], *x[1]),
        [(b"a", ["big"]), (b"", []), (b"a", []), (b"ab", []), (b"\xff", [])],
    ),
    "sum floating point accuracy": (
        lambda x: sum(x),
        [[1.0, 2.0], [1e16, 1.0, -1e16], [0.1] * 10, [1e20, 2.0, 3.0, -1e20], [1e16, -1.0, -1e16]],
    ),
    "sum complex accuracy": (
        lambda x: str(sum(x)),
        [[1j, 2j], [1e16j, 1j, -1e16j], [0.1j] * 10, [1e20j, 2j, 3j, -1e20j], [1e16 + 1e16j, 1 + 2j, -1e16 - 1e16j]],
    ),
    "map strict": (
        lambda x: list(map(operator.add, [1, 2], x[0], **x[1])),
        [
            ([3, 4], {}),
            ([1], {"strict": True}),
            ([8, 13, 21, 34], {"strict": True}),
            ([], {"strict": True}),
            ([2, 3], {"strict": True}),
            ([], {"strict": False}),
            ([3, 4, 5], {"strict": True}),
        ],
    ),
    "zip strict": (
        lambda x: list(zip([1, 2], x[0], **x[1])),  # noqa: B905 Python 3.9 rejects strict.
        [
            ([3, 4], {}),
            ([1], {"strict": True}),
            ([2, 3], {"strict": True}),
            ([], {"strict": False}),
            ([3, 4, 5], {"strict": True}),
        ],
    ),
    "slice hashable": (
        lambda x: x in {0: "start"},
        [0, slice(1), slice(None, 2), slice(0, 1, 2), slice(None, None, -1)],
    ),
    "collections.Counter equality": (
        lambda x: collections.Counter(x[0]) == collections.Counter(x[1]),
        [
            ({"a": 1}, {"a": 1}),
            ({}, {"b": 0}),
            ({"a": 1}, {"a": 1, "b": 0}),
            ({"a": 0}, {"b": 0}),
            ({"a": -1}, {"a": -1, "c": 0}),
        ],
    ),
    "collections.Counter rich comparison": (
        lambda x: x[0](collections.Counter(a=1), collections.Counter(x[1])),
        [
            (operator.eq, {"a": 1}),
            (operator.le, {"a": 1}),
            (operator.lt, {"a": 2}),
            (operator.ge, {}),
            (operator.gt, {"b": 1}),
        ],
    ),
    "functools.reduce initial": (
        lambda x: functools.reduce(operator.add, x[0], **x[1]),
        [
            ([1, 2], {}),
            ([], {"initial": 1}),
            ([1], {"initial": 2}),
            (["a"], {"initial": "b"}),
            ([2, 3], {"initial": 0}),
        ],
    ),
    "bisect.bisect_left key": (
        lambda x: bisect.bisect_left(x[0], x[1], **x[2]),
        [
            ([1, 2], 1, {}),
            (["aa", "bbb"], 3, {"key": len}),
            ([-1, -2], 2, {"key": abs}),
            ([], 0, {"key": abs}),
            (["a", "b"], 1, {"key": len}),
        ],
    ),
    "math.nextafter steps": (
        lambda x: math.nextafter(1.0, 2.0, **x),
        [{}, {"steps": 0}, {"steps": 2}, {"steps": 3}, {"steps": -1}],
    ),
    "math.pow special cases": (lambda x: math.pow(*x), [(2, 3), (0.0, -math.inf), (-0.0, -math.inf)]),
    "statistics.fmean weights": (
        lambda x: statistics.fmean([1, 3], **x),
        [{}, {"weights": [1, 3]}, {"weights": [0, 1]}, {"weights": [1]}, {"weights": [0, 0]}],
    ),
    "statistics.quantiles single": (lambda x: statistics.quantiles(x), [[1, 2], [1], [0], [-2], [1.5], [37.125]]),
    "statistics.linear_regression proportional": (
        lambda x: tuple(statistics.linear_regression([1, 2], x[0], **x[1])),
        [
            ([2, 4], {}),
            ([3, 5], {"proportional": True}),
            ([1, 1], {"proportional": False}),
            ([0, 0], {"proportional": True}),
            ([2, 3], {"proportional": True}),
        ],
    ),
    "statistics.correlation ranked": (
        lambda x: round(statistics.correlation([1, 2, 3], x[0], **x[1]), 8),
        [
            ([1, 2, 4], {}),
            ([1, 2, 4], {"method": "ranked"}),
            ([3, 2, 1], {"method": "ranked"}),
            ([1, 1, 2], {"method": "ranked"}),
            ([2, 3, 1], {"method": "linear"}),
        ],
    ),
    "statistics.harmonic_mean weights": (
        lambda x: statistics.harmonic_mean([1, 3], **x),
        [{}, {"weights": [1, 3]}, {"weights": [0, 1]}, {"weights": [1]}, {"weights": [0, 0]}],
    ),
    "fractions.Fraction string whitespace": (
        lambda x: str(fractions.Fraction(x)),
        ["1/2", "1 / 2", "2/ 3", "4 /5", " -6 / 8 "],
    ),
    "fractions.Fraction underscores": (
        lambda x: str(fractions.Fraction(x)),
        ["1/2", "1_0/2", "1/1_0", "2_000", "1.2_5"],
    ),
    "fractions.Fraction formatting": (
        lambda x: format(fractions.Fraction(1, 3), x),
        ["", ".2f", ".0%", "8.3e", ">10", "+", "_"],
    ),
    "decimal.Decimal formatting": (
        lambda x: format(decimal.Decimal("-0.01"), x),
        [".2f", "z.1f", "z.0f", "z.0%", "_f"],
    ),
    "random.sample counts": (
        lambda x: random.Random(19).sample(["a", "b"], x[0], **x[1]),
        [(1, {}), (2, {"counts": [2, 3]})],
    ),
    "random.randrange noninteger": (lambda x: random.Random(19).randrange(x), [5, 4.0, 5.0, 0.0, -1.0]),
    "random.seed supported types": (lambda x: random.Random(x).getrandbits(8), [1, (1, 2), (3,), (), (7, 9)]),
}


def observe(call, value):
    try:
        result = call(value)
    except (
        AttributeError,
        IndexError,
        KeyError,
        TypeError,
        ValueError,
        OverflowError,
        re.error,
        ZeroDivisionError,
    ) as error:
        return ["raises", type(error).__name__]
    return [type(result).__name__, ascii(result)]


def display(value):
    if callable(value):
        return value.__name__
    if isinstance(value, tuple):
        return "(" + "".join(display(item) + "," for item in value) + ")"
    if isinstance(value, dict):
        return "{" + ",".join(repr(k) + ":" + display(v) for k, v in value.items()) + "}"
    return ascii(value)


def main():
    warnings.simplefilter("ignore")
    results = {}
    for name, (call, inputs) in CASES.items():
        results[name] = [[display(x), observe(call, x)] for x in inputs]
    sys.stdout.write(json.dumps({"version": sys.version.split()[0], "results": results}, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
