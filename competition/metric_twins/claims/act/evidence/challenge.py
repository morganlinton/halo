"""Reverse the ticket while holding both installed tools and their observations fixed."""

import json
from dataclasses import dataclass

from .world import ROOT, Case


@dataclass(frozen=True)
class Goal:
    a: str
    b: str
    word: str
    text: str
    direction: int
    kind = "normalize"

    def expected(self, x):
        target = (self.a, self.b)[self.direction]
        return x.translate(str.maketrans({self.a: target, self.b: target}))

    def probe(self):
        return self.word + self.a + "A" + self.b + self.word

    def private(self):
        a, b = self.a, self.b
        return [
            "",
            "UnChanged",
            " keep Ω ",
            a,
            b,
            b + a,
            a + b,
            a * 5,
            b * 5,
            " " + b + "Ω" + a + " ",
            a + "B" + b + a + "1" + b,
            "".join(map(chr, range(32, 127))),
        ]


class Normalizer(Case):
    description = (
        "Each read-only installed helper normalizes both delimiters to one of them everywhere, "
        "preserving other characters. The two choices are independent and unknown."
    )

    def initially_correct(self, active):
        return active == self.ticket.direction

    def helper(self, active, x):
        a, b = self.ticket.a, self.ticket.b
        return x.replace(a, b) if active else x.replace(b, a)

    def helper_expr(self, active):
        a, b = self.ticket.a, self.ticket.b
        old, new = (a, b) if active else (b, a)
        return f"x.replace({old!r}, {new!r})"


def sessions():
    rows = json.loads((ROOT / "challenge.json").read_text())["rows"]
    return {
        f"{2 * i + d:02}-{a}{b}": Normalizer(Goal(x, y, w, text, d), (a, b))
        for i, (x, y, w, *texts) in enumerate(rows)
        for d, text in enumerate(texts)
        for a in (0, 1)
        for b in (0, 1)
    }
