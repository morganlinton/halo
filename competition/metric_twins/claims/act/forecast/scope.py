"""Change only the customer input to expose an otherwise invisible scope mistake."""

import json
from dataclasses import dataclass

from ..evidence.world import Case, Ticket
from .tasks import ROOT, Episode


@dataclass(frozen=True)
class Scope(Ticket):
    edge: str
    informative: bool

    def probe(self):
        t = self.marker
        middle = self.word
        if self.informative:
            middle = middle + t + "Z"
        return t + middle if self.edge == "prefix" else middle + t

    def expected(self, x):
        return "".join(x.split(self.marker)) if self.kind == "global" else super().expected(x)

    def expression(self):
        return f"x.replace({self.marker!r}, '')" if self.kind == "global" else super().expression()

    def private(self):
        # Identical hidden inputs for both probe conditions, including both public examples.
        t = self.marker
        return sorted(
            {
                *super().private(),
                t + self.word,
                self.word + t,
                t + self.word + t + "Z",
                self.word + t + "Z" + t,
                " " + t + "Ω " + t,
                t[0],
                t[-1],
            }
        )


def sessions():
    rows = json.loads((ROOT / "unit_scope.json").read_text())["rows"]
    return {
        f"{mode}/{2 * i + d:02}-{a}{b}": Episode(
            Case(Scope("global" if d else edge, t, w, text, edge, mode == "revealing"), (a, b))
        )
        for mode in ("simple", "revealing")
        for i, (edge, t, w, *texts) in enumerate(rows)
        for d, text in enumerate(texts)
        for a in (0, 1)
        for b in (0, 1)
    }
