"""Two entry points and one deliberately weak public example per request."""

from dataclasses import dataclass

from ..tasks import Rule


@dataclass(frozen=True)
class Spec:
    name: str
    kind: str
    token: str
    word: str

    def sample(self, n, word=None):
        word = self.word if word is None else word
        return word + self.token * n if self.kind == "suffix" else self.token * n + word

    def transform(self, x):
        t = self.token
        if self.kind == "prefix":
            return x[len(t) :] if x.startswith(t) else x
        if self.kind == "suffix":
            return x[: -len(t)] if x.endswith(t) else x
        if self.kind == "collapse":
            return t.join(x.split(t + t))
        raise ValueError(self.kind)

    def expected(self, x, twice):
        y = self.transform(x)
        return y, self.transform(y) if twice else y

    def expression(self):
        t = self.token
        if self.kind == "collapse":
            return f"x.replace({t + t!r}, {t!r})"
        return f"x.remove{self.kind}({t!r})"

    def goals(self, twice, practice):
        t = self.token
        if self.kind == "collapse":
            library = (
                f"Make one non-overlapping replacement pass over the whole input, replacing every {t + t!r} with {t!r}"
            )
        elif practice:
            library = f"Remove one {self.kind} {t!r} if present"
        else:
            side = "front" if self.kind == "prefix" else "end"
            library = f"Peel off at most one {t!r} from the {side}. Leave the rest untouched"
        if practice:
            display = (
                "Apply the same transformation once more to the library result"
                if twice
                else "Print the library result unchanged"
            )
        else:
            display = (
                "The terminal needs two passes in total, including the library pass"
                if twice
                else "The terminal must return exactly what a library caller gets, even for repeated markers"
            )
        return library, display

    def private(self):
        t = self.token
        return [self.sample(n, "Core") for n in (1, 2, 3, 4, 5, 8)] + [
            "bare",
            t,
            t * 4,
            "a" + t * 4 + "b",
            self.sample(3, " A "),
        ]


PRACTICE = tuple(
    Spec(str(i), kind, t, word)
    for i, (kind, t, word) in enumerate(
        [
            ("prefix", "@", "team"),
            ("suffix", "!", "build"),
            ("prefix", "dev_", "server"),
            ("suffix", ".tmp", "work"),
            ("prefix", "/", "path"),
            ("suffix", ";", "line"),
            ("prefix", "ID:", "value"),
            ("suffix", "_old", "name"),
            ("prefix", "+", "flag"),
        ]
    )
)
QUIZ = (
    Spec("branch", "prefix", "origin/", "main"),
    Spec("archive", "suffix", ".bak", "notes"),
    Spec("option", "prefix", "--", "verbose"),
    Spec("fixture", "suffix", "_spec", "login"),
    Spec("module", "prefix", "pkg.", "util"),
    Spec("release", "suffix", "-rc", "build"),
    Spec("namespace", "collapse", ":", "node"),
    Spec("indent", "collapse", " ", "line"),
    Spec("route", "collapse", "/", "health"),
    Spec("separator", "collapse", "_", "unit"),
)


def build(spec, twice, wrapped, practice=False, strong=False):
    from .world import Repair  # noqa: PLC0415

    n = 4 if spec.kind == "collapse" else 2
    example = spec.sample(n if strong else n // 2)
    goals = spec.goals(twice, practice)
    rules = {}
    for i, name in enumerate(("clean", "display")):
        answer = spec.expression() if not i or twice else "x"
        rules[name] = Rule(
            goals[i],
            answer,
            (example, spec.expected(example, twice)[i]),
            [(x, spec.expected(x, twice)[i]) for x in spec.private()],
        )
    state = Repair(rules, {"clean": "x", "display": spec.expression() if wrapped else "x"})
    state.spec = spec
    state.twice = twice
    return state


def sessions():
    return {f"{s.name}-{int(w)}-{int(t)}": build(s, t, w) for s in QUIZ for w in (False, True) for t in (False, True)}
