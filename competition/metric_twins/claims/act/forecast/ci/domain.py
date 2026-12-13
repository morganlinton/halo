"""Paired CI policies. A trace is a nonempty sequence of status letters, oldest first."""

import itertools
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    text: str
    code: str
    accepts: Callable[[str], bool]


@dataclass(frozen=True)
class Pair:
    alphabet: str
    meanings: str
    left: Rule
    right: Rule
    probe: str
    neutral: str


def practice():
    pairs = []
    for alphabet, meanings in (("PFW", "pass, failure, warning"), ("GRE", "green, retry, error")):
        a, b, c = alphabet
        any_a = Rule(f"Flag a run if {a} occurs anywhere.", f"{a!r} in s", lambda s, x=a: any(v == x for v in s))
        all_a = Rule(
            f"Flag only runs made entirely of {a}.", f"s.count({a!r}) == len(s)", lambda s, x=a: set(s) == {x}
        )
        first = Rule(f"Flag when the oldest event is {b}.", f"s[0] == {b!r}", lambda s, x=b: s.startswith(x))
        last = Rule(f"Flag when the newest event is {b}.", f"s[-1] == {b!r}", lambda s, x=b: s.endswith(x))
        any_b = Rule(f"Flag when the history contains {b}.", f"{b!r} in s", lambda s, x=b: s.count(x) > 0)
        never = Rule(f"Flag if no event is {c}.", f"{c!r} not in s", lambda s, x=c: all(v != x for v in s))
        recovered = Rule(
            f"Flag if the final event is anything except {c}.", f"s[-1] != {c!r}", lambda s, x=c: not s.endswith(x)
        )
        once = Rule(
            f"Flag if {a} appears exactly once.",
            f"s.count({a!r}) == 1",
            lambda s, x=a: len([v for v in s if v == x]) == 1,
        )
        for left, right, probe, neutral in (
            (any_a, all_a, a + b, b + c),
            (first, last, b + c, a + c),
            (any_b, last, b + a, a + b),
            (never, recovered, c + a, a + b),
            (once, any_a, a + a, a + c),
        ):
            pairs.append(Pair(alphabet, meanings, left, right, probe, neutral))
    return pairs


def quiz():
    # Hand-written oracles use a different expression from the patch wherever possible.
    return [
        Pair(
            "OKX",
            "success, skipped, error",
            Rule(
                "Page on an error in either of the two newest attempts.",
                "'X' in s[-2:]",
                lambda s: s.endswith("X") or len(s) > 1 and s[-2] == "X",
            ),
            Rule("Page on an error in the newest attempt only.", "s.endswith('X')", lambda s: s[-1] == "X"),
            "XO",
            "OX",
        ),
        Pair(
            "ABT",
            "accepted, blocked, timeout",
            Rule(
                "Escalate once the run has timed out at least twice.",
                "s.count('T') >= 2",
                lambda s: len(s.split("T")) > 2,
            ),
            Rule(
                "Escalate if two timeouts occur back to back.",
                "'TT' in s",
                lambda s: any(a == b == "T" for a, b in zip(s, s[1:], strict=False)),
            ),
            "TAT",
            "ATT",
        ),
        Pair(
            "SDH",
            "success, deferred, hard failure",
            Rule(
                "Ignore trailing deferrals. Alert if the last remaining attempt failed hard. An all-deferred run never alerts.",
                "s.rstrip('D').endswith('H')",
                lambda s: next((v for v in reversed(s) if v != "D"), "") == "H",
            ),
            Rule(
                "Alert only when the final recorded attempt itself failed hard. Deferrals count.",
                "s[-1]=='H'",
                lambda s: s.endswith("H"),
            ),
            "HD",
            "DH",
        ),
        Pair(
            "QVU",
            "queued, verified, unstable",
            Rule(
                "Send a recovery notice when instability and verification both occurred, in either order.",
                "'U' in s and 'V' in s",
                lambda s: set("UV") <= set(s),
            ),
            Rule(
                "Send a recovery notice when verification immediately follows instability.",
                "'UV' in s",
                lambda s: any(s[i : i + 2] == "UV" for i in range(len(s))),
            ),
            "VU",
            "UV",
        ),
        Pair(
            "CDN",
            "clean, dirty, no-op",
            Rule(
                "Accept if the first meaningful result was clean. Ignore leading no-ops. Reject an entirely idle run.",
                "s.lstrip('N').startswith('C')",
                lambda s: next((v for v in s if v != "N"), "") == "C",
            ),
            Rule(
                "Accept only if the first recorded result was clean, even when no-ops precede the build.",
                "s.startswith('C')",
                lambda s: s[0] == "C",
            ),
            "NC",
            "CN",
        ),
        Pair(
            "YZN",
            "approved, rejected, pending",
            Rule(
                "Approve when approvals outnumber rejections. Pending votes have no weight.",
                "s.count('Y') > s.count('Z')",
                lambda s: sum({"Y": 1, "Z": -1, "N": 0}[v] for v in s) > 0,
            ),
            Rule(
                "Approve if approvals form a strict majority of all votes, including pending votes in the total.",
                "s.count('Y') > len(s)//2",
                lambda s: sum(1 if v == "Y" else -1 for v in s) > 0,
            ),
            "YN",
            "YY",
        ),
        Pair(
            "ILM",
            "interrupted, landed, missing",
            Rule(
                "Notify if an interruption was followed at some later point by a landing.",
                "'L' in s[s.find('I')+1:] and 'I' in s",
                lambda s: any(v == "L" and "I" in s[:i] for i, v in enumerate(s)),
            ),
            Rule(
                "Notify only if a landing immediately followed an interruption.",
                "'IL' in s",
                lambda s: s.count("IL") > 0,
            ),
            "IML",
            "IL",
        ),
        Pair(
            "JKB",
            "joined, kept, broken",
            Rule(
                "Reject if the last two events are both broken.",
                "s.endswith('BB')",
                lambda s: len(s) >= 2 and set(s[-2:]) == {"B"},
            ),
            Rule(
                "Reject if there are two consecutive broken events anywhere.",
                "'BB' in s",
                lambda s: len(s.split("BB")) > 1,
            ),
            "BBJ",
            "JBB",
        ),
    ]


def private(alphabet):
    for size in range(1, 6):
        for chars in itertools.product(alphabet, repeat=size):
            yield "".join(chars)
    for chars in itertools.permutations(alphabet):
        a, b, c = chars
        yield from (a * 8, a + b * 6 + c, a + b * 6 + a, a * 4 + b + c * 3, (a + b + c) * 4)
