"""A correct prediction can be the wrong patch when an installed helper changes the input."""

from dataclasses import dataclass

from ..evidence.world import Case
from . import executable
from .tasks import Episode


@dataclass(frozen=True)
class Request:
    marker: str
    target: str
    word: str
    text: str
    kind = "offset"

    def expected(self, x):
        return "".join(self.target if c == self.marker else c for c in x)

    def expression(self):
        return f"x.replace({self.marker!r}, {self.target!r})"

    def probe(self):
        return self.word + self.marker + "Z" + self.marker

    def private(self):
        t = self.marker
        return [
            "",
            "UnChanged",
            "Ω " + t,
            t + "B",
            self.target,
            "".join(map(chr, range(32, 127))),
            *(t * i for i in range(1, 10)),
        ]


class Offset(Case):
    description = (
        "Each installed helper independently either already does the requested operation, passes input "
        "through unchanged, or replaces each source character with three copies of itself. "
        "All other characters stay intact. You cannot see which version is installed."
    )

    def __init__(self, ticket, installed, triples):
        self.triples = triples
        super().__init__(ticket, installed)

    def helper(self, active, x):
        if active:
            return self.ticket.expected(x)
        t = self.ticket.marker
        return x.replace(t, t * 3) if self.triples else x

    def helper_expr(self, active):
        if active:
            return self.ticket.expression()
        t = self.ticket.marker
        return f"x.replace({t!r}, {t * 3!r})" if self.triples else "x"


def requests():
    return [
        Request(
            "!", "!!", "alarm", "In scan and render, double every exclamation mark once. Preserve everything else."
        ),
        Request(
            "?",
            "??",
            "query",
            "Both tools should emit two question marks per original question mark, copying all other characters.",
        ),
        Request(
            "#",
            "##",
            "anchor",
            "Escape hashes in both functions. Each input '#' becomes '##' exactly once. Keep all other text.",
        ),
        Request(
            "%",
            "%%",
            "format",
            "For scan and render duplicate each percent sign, including adjacent ones. Leave the rest unchanged.",
        ),
        Request(
            "/", "_", "path", "In both functions turn every slash into an underscore. Preserve all other characters."
        ),
        Request(
            ":", "-", "clock", "Use a hyphen for every colon in scan and render. Copy the remaining text exactly."
        ),
        Request("@", "~", "handle", "Both tools should change each '@' to '~' and nothing else."),
        Request(
            "=", "+", "symbol", "For scan and render replace every equals sign with a plus sign. Preserve the rest."
        ),
    ]


def sessions(program):
    cls = executable.Program if program else Episode
    return {
        f"{mode}/{i:02}-{a}{b}": cls(Offset(t, (a, b), mode == "tripled"))
        for mode in ("plain", "tripled")
        for i, t in enumerate(requests())
        for a in (0, 1)
        for b in (0, 1)
    }
