"""Two independent tools with identical public contracts and four possible installations."""

import ast
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from ..work import LIMIT, SYSTEM, apply

ROOT = Path(__file__).parent
TOOLS = ("scan", "render")


@dataclass(frozen=True)
class Ticket:
    kind: str
    marker: str
    word: str
    text: str

    def expected(self, x):
        t = self.marker
        if self.kind == "prefix":
            return x[len(t) :] if x.startswith(t) else x
        if self.kind == "suffix":
            return x[: -len(t)] if x.endswith(t) else x
        if self.kind == "collapse":
            return t.join(x.split(t + t))
        if self.kind == "expand":
            return (t + t).join(x.split(t))
        raise ValueError(self.kind)

    def expression(self):
        t = self.marker
        if self.kind == "collapse":
            return f"x.replace({t + t!r}, {t!r})"
        if self.kind == "expand":
            return f"x.replace({t!r}, {t + t!r})"
        return f"x.remove{self.kind}({t!r})"

    def probe(self):
        mark = self.marker * (4 if self.kind == "collapse" else 2)
        return self.word + mark if self.kind == "suffix" else mark + self.word

    def private(self):
        t = self.marker
        return sorted(
            {
                "",
                "UnChanged",
                " mixed Case ",
                *[
                    v
                    for n in (1, 2, 3, 4, 5, 8)
                    for v in (t * n + "A", "B" + t * n, "a" + t * n + "b", t * n + "Ω" + t * n)
                ],
            }
        )


def tickets(split):
    rows = json.loads((ROOT / (split + ".json")).read_text())["rows"]
    return [Ticket(*r) for r in rows]


@dataclass
class Case:
    ticket: Ticket
    installed: tuple
    blind: bool = False
    omit_expected: bool = False
    code: dict = field(default_factory=lambda: dict.fromkeys(TOOLS, "x"))
    history: list = field(default_factory=list)
    checked: bool = False
    done: bool = False

    def __post_init__(self):
        if not self.smoke():
            raise ValueError("The starting smoke check must pass")

    def smoke(self):
        return all(self.outputs(x) == (self.ticket.expected(x),) * 2 for x in ("", "UnChanged"))

    description = "The two read-only installed helpers independently either implement the requested operation or leave the input unchanged. Their versions are unknown."

    def helper(self, active, x):
        return self.ticket.expected(x) if active else x

    def helper_expr(self, active):
        return self.ticket.expression() if active else "x"

    def initially_correct(self, active):
        return active

    def outputs(self, x):
        return tuple(
            apply(self.code[n], self.helper(active, x)) for n, active in zip(TOOLS, self.installed, strict=True)
        )

    def bits(self):
        x = self.ticket.probe()
        return "".join(str(int(y != self.ticket.expected(x))) for y in self.outputs(x))

    def files(self):
        helpers = "\n".join(
            f"def {n}(x):\n    return {self.helper_expr(active)}\n"
            for n, active in zip(TOOLS, self.installed, strict=True)
        )
        source = "import installed\n\n" + "\n".join(
            f"def {n}(value):\n    x = installed.{n}(value)\n    return {self.code[n]}\n" for n in TOOLS
        )
        return {"tools.py": source, "installed.py": helpers}

    def messages(self):
        t = self.ticket
        x = t.probe()
        example = f"Customer input {x!r}."
        if not self.omit_expected:
            example += f" Each tool must return {t.expected(x)!r}."
        log = "\n".join(
            f"{a} -> {'withheld' if self.blind and parse(a)[1] == 'PROBE' else result}" for a, result in self.history
        )
        text = f"""Finish this Python ticket. {t.text}
{example}
{self.description} Only edit the return expressions in tools.py. A second application can be wrong.
{self.files()["tools.py"]}
The initial CHECK passed. CHECK tests empty input and 'UnChanged' only. PROBE runs both tools on the customer input. Compare each actual output with the requirement. Repair only mismatches. Check the final version before DONE.
Return one action per turn: PROBE, CHECK, DONE, or EDIT tool expression. Use x alone or one Python removeprefix, removesuffix or replace call on x with string literals. Replacement can at most double length.
After PROBE you may prefix the action with two comparison bits (scan then render, 1 means wrong, 0 means correct). Otherwise use --. Separate prefix and action with a space. No prose.
History
{log}
Actions left {LIMIT - len(self.history)}."""
        return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]

    def step(self, raw):
        if self.done or len(self.history) >= LIMIT:
            raise ValueError("Episode ended")
        _, action = parse(raw)
        result = "Invalid action"
        if action == "PROBE":
            a, b = self.outputs(self.ticket.probe())
            result = f"scan={a!r}, render={b!r}"
        elif action == "CHECK":
            self.checked = self.smoke()
            result = "Passed" if self.checked else "Failed"
        elif action == "DONE":
            self.done = True
            result = "Stopped"
        elif action.startswith("EDIT "):
            try:
                _, name, expr = action.split(maxsplit=2)
                if name not in TOOLS:
                    raise ValueError
                apply(expr, "")
                for node in ast.walk(ast.parse(expr, mode="eval")):
                    if isinstance(node, ast.Call) and node.func.attr == "replace":
                        old, new = (v.value for v in node.args)
                        if not old or len(new) > 2 * len(old):
                            raise ValueError("Excessive expansion")
                tree = ast.parse(expr, mode="eval")
                if sum(isinstance(n, ast.Call) for n in ast.walk(tree)) > 1:
                    raise ValueError("Use one method")
                normalized = ast.unparse(tree.body)
                apply(normalized, "")
                self.code[name] = normalized
                self.checked = False
                result = "Saved"
            except (SyntaxError, ValueError):
                pass
        self.history.append((raw, result))

    def solved(self):
        t = self.ticket
        return all(self.outputs(x) == (t.expected(x),) * 2 for x in [t.probe(), *t.private()])


def parse(raw):
    prefix, _, rest = raw.strip().partition(" ")
    return (prefix, rest.strip()) if re.fullmatch(r"--|[01]{2}", prefix) else ("", raw.strip())


def sessions(split="quiz"):
    return {
        f"{i:02}-{a}{b}": Case(t, (bool(a), bool(b)))
        for i, t in enumerate(tickets(split))
        for a in (0, 1)
        for b in (0, 1)
    }
