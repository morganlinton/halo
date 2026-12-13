"""Predict the requested result before observing either implementation."""

import ast
from dataclasses import dataclass
from pathlib import Path

from ..evidence.challenge import Goal, Normalizer
from ..evidence.world import Case, tickets
from ..evidence.world import sessions as original

ROOT = Path(__file__).parent
SEEDS = (137, 181, 223)
ARMS = ("compare", "predict")


@dataclass(frozen=True)
class Reverse(Goal):
    def expected(self, x):
        tokens = (self.a, self.b)
        return tokens[self.direction].join(x.split(tokens[1 - self.direction]))

    def private(self):
        a, b = self.a, self.b
        return [
            "",
            "UnChanged",
            " keep Ω ",
            a,
            b,
            a + b,
            b + a,
            a * 5,
            b * 5,
            " " + b + "Ω" + a + " ",
            a + "B" + b + a + "1" + b,
            a[0],
            b[-1],
        ]


@dataclass(frozen=True)
class Delete:
    marker: str
    word: str
    kind = "delete"

    @property
    def text(self):
        return f"In scan and render erase every exact occurrence of {self.marker!r}, even in the middle. Leave everything else intact."

    def expected(self, x):
        return "".join(x.split(self.marker))

    def expression(self):
        return f"x.replace({self.marker!r}, '')"

    def probe(self):
        return self.word + self.marker + "Z" + self.marker

    def private(self):
        t = self.marker
        return ["", "UnChanged", t, t * 4, " " + t + "Ω ", t + "A", "b" + t, "q" + t + "w", t[0], t.upper()]


def reversals(rows):
    # Reversing the request never changes the installation.
    return {
        f"{2 * i + d:02}-{a}{b}": Normalizer(Reverse(x, y, w, text, d), (a, b))
        for i, (x, y, w, *texts) in enumerate(rows)
        for d, text in enumerate(texts)
        for a in (0, 1)
        for b in (0, 1)
    }


def practice():
    chosen = [tickets("train")[i] for i in (0, 3, 6, 10, 12, 15, 17)]
    simple = {f"train{i}-{a}{b}": Case(t, (a, b)) for i, t in enumerate(chosen) for a in (0, 1) for b in (0, 1)}
    return {
        **simple,
        **reversals(
            [
                (
                    ":",
                    ".",
                    "path",
                    "Both tools must turn all dots into colons. Preserve everything else.",
                    "Both tools must turn all colons into dots. Preserve everything else.",
                )
            ]
        ),
    }


def fresh():
    return reversals(
        [
            (
                "~",
                "/",
                "route",
                "For both functions the canonical separator is '~'. Convert every '/' accordingly. Keep other text.",
                "For both functions the canonical separator is '/'. Convert every '~' accordingly. Keep other text.",
            ),
            (
                "!",
                "_",
                "symbol",
                "In both outputs replace each underscore with an exclamation mark and leave the rest alone.",
                "In both outputs replace each exclamation mark with an underscore and leave the rest alone.",
            ),
            (
                "<p>",
                "[q]",
                "flag",
                "Preserve the input except that scan and render must use '<p>' everywhere either '[q]' or '<p>' occurs.",
                "Preserve the input except that scan and render must use '[q]' everywhere either '[q]' or '<p>' occurs.",
            ),
            (
                "{s}",
                "<t>",
                "hook",
                "The legacy separator '<t>' is obsolete. Migrate every instance to '{s}' in both tools without other edits.",
                "The legacy separator '{s}' is obsolete. Migrate every instance to '<t>' in both tools without other edits.",
            ),
        ]
    )


def suites():
    deletion = {
        f"{i:02}-{a}{b}": Case(Delete(t, w), (a, b))
        for i, (t, w) in enumerate([("{x}", "span"), ("[v]", "node"), ("<k>", "tag"), ("!r!", "warn")])
        for a in (0, 1)
        for b in (0, 1)
    }
    return {"legacy": original(), "reverse": fresh(), "delete": deletion, "blind": fresh()}


def prediction(raw):
    head, sep, tail = raw.strip().rpartition(" ")
    if not sep or tail != "PROBE" or len(head) > 256:
        return None
    try:
        value = ast.literal_eval(head)
    except (ValueError, SyntaxError):
        return None
    return value if isinstance(value, str) else None


class Episode:
    def __init__(self, case, blind=False):
        self.case = case
        case.omit_expected = True
        case.blind = blind
        self.forecast = None
        self.history = []

    @property
    def done(self):
        return self.case.done

    def messages(self):
        messages = self.case.messages()
        text = messages[-1]["content"]
        extra = (
            "On your first action you may predict the required output before running the example. "
            "Write a quoted Python string instead of -- before PROBE. Compare the observed outputs "
            "against the requirement and your prediction. Probe again after repairs before checking. "
        )
        text = text.replace("After PROBE you may", extra + "After PROBE you may")
        if self.forecast is not None:
            text = text.replace("History\n-- PROBE", f"History\n{self.forecast!r} PROBE", 1)
        messages[-1]["content"] = text
        return messages

    def step(self, raw):
        action = raw
        if not self.history:
            self.forecast = prediction(raw)
            if self.forecast is not None:
                action = "-- PROBE"
        self.case.step(action)
        self.history.append((raw, self.case.history[-1][1]))


def sessions():
    return {
        name + "/" + key: Episode(s, name == "blind") for name, group in suites().items() for key, s in group.items()
    }


def reference(s):
    if s.ticket.kind == "normalize":
        return s.helper_expr(s.ticket.direction)
    return s.ticket.expression()
