"""Paired developer requests with opaque dependencies and independently executable predictions."""

import json
from dataclasses import dataclass
from pathlib import Path

from ...work import SYSTEM, apply
from ..witness import Unsupported, operation, shortest

ROOT = Path(__file__).parent
ARMS = ("plain", "plan", "compare")
SEEDS = (503, 547, 593)


def rules(family, letters):
    a, b, c, d = letters
    lead = ("lead", a, "")
    tail = ("tail", a, "")
    drop = (a, "")
    change = (c, d)
    return (
        ([(a, b)], [(b, a)]),
        ([(a, b)], [drop]),
        ([(a, a + a)], [(a, b)]),
        ([(a, b), change], [(b, a), (d, c)]),
        ([lead], [tail]),
        ([(a, b)], [(a, c)]),
        ([(a, b), (d, c)], [(b, a), change]),
        ([lead, change], [drop, change]),
        ([tail, change], [drop, change]),
        ([(a, a + a), (c, "")], [(c, c + c), drop]),
        ([drop, change], [(c, ""), (a, d)]),
        ([lead, change], [tail, change]),
    )[family]


def reference(ops, x):
    for op in ops:
        if len(op) == 2:
            x = op[1].join(x.split(op[0]))
        elif op[0] == "lead" and x.startswith(op[1]):
            x = x[len(op[1]) :]
        elif op[0] == "tail" and x.endswith(op[1]):
            x = x[: -len(op[1])] if op[1] else x
    return x


def expression(ops):
    code = "x"
    for op in ops:
        if len(op) == 2:
            code += f".replace({op[0]!r}, {op[1]!r})"
        else:
            method = "removeprefix" if op[0] == "lead" else "removesuffix"
            code += f".{method}({op[1]!r})"
    return code


@dataclass(frozen=True)
class Ticket:
    family: int
    letters: str
    tools: tuple
    text: str
    direction: int
    depth: int

    @property
    def ops(self):
        return rules(self.family, self.letters)[self.direction]

    def probe(self):
        a, b, c, d = self.letters
        # Unequal runs at the two ends expose prefix/suffix confusion.
        return a + a + "r" + b + c + c + d + a + "v" + a

    def expected(self, x):
        return reference(self.ops, x)


def normalize(raw):
    action = raw.strip()
    if action[:2] in ("00", "01", "10", "11") and action[2:3] == " ":
        action = action[3:]
    return action


class Episode:
    def __init__(self, ticket, working, hidden=False):
        self.ticket = ticket
        self.working = working
        self.hidden = hidden
        self.code = ["x", "x"]
        self.history = []
        self.done = self.checked = False
        self.plan = None
        self.observed = None
        self.edited = set()
        self.last_test = False

    def layers(self, i):
        if self.working[i]:
            return [self.ticket.ops]
        a = self.ticket.letters[0]
        # Two independent helpers. The second has the complementary depth.
        depth = self.ticket.depth if i == 0 else 3 - self.ticket.depth
        return [[(a, "~" + a)] for _ in range(depth)]

    def actual(self, x):
        values = []
        for i, code in enumerate(self.code):
            y = x
            for layer in self.layers(i):
                y = apply(expression(layer), y)
            values.append(apply(code, y))
        return values

    def messages(self):
        t = self.ticket
        code = "\n".join(
            f"def {name}(value):\n    x = installed.{name}(value)\n    return {expr}"
            for name, expr in zip(t.tools, self.code, strict=True)
        )
        history = "\n".join(f"{a} -> {v}" for a, v in self.history)
        prompt = f"""Finish this Python ticket. {t.text}
Customer input {t.probe()!r}. Quoted characters are literal. Each hidden helper independently implements the request, passes input through, or inserts one to three tildes immediately before every occurrence of one character. Keep working wrappers intact. CHECK only tests empty input and 'neutral'. The starter passed.
{code}
Predict the required behavior independently, compare both outputs, repair discrepancies, probe the final version and CHECK before DONE.
One action per turn, no prose. PLAN expression predicts the required transformation on x and runs PROBE on the first turn. PROBE shows both current outputs. EDIT name expression replaces a wrapper return. CHECK tests the current code. DONE stops. Use x with up to four chained Python replace, removeprefix or removesuffix calls on literal strings. Optionally prefix any action with two comparison bits in function order (1 means wrong).
History
{history}
Actions left {7 - len(self.history)}."""
        return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]

    def step(self, raw):
        if self.done or len(self.history) >= 7:
            raise ValueError("Episode ended")
        t = self.ticket
        action = normalize(raw)
        reply = "Invalid action"
        try:
            if action.startswith("PLAN ") and not self.history:
                expr = action[5:]
                operation(expr)
                predicted = apply(expr, t.probe())
                self.plan = expr
                action = "PROBE"
            if action == "PROBE":
                self.observed = self.actual(t.probe())
                reply = "withheld" if self.hidden else repr(self.observed)
                if not self.history and self.plan:
                    reply = f"Predicted {predicted!r}. Observed " + reply
                self.last_test = True
            elif action.startswith("EDIT "):
                _, name, expr = action.split(maxsplit=2)
                i = t.tools.index(name)
                operation(expr)
                apply(expr, t.probe())
                self.code[i] = expr
                self.edited.add(i)
                self.checked = self.last_test = False
                reply = "Saved"
            elif action == "CHECK":
                self.checked = all(self.actual(x) == [t.expected(x)] * 2 for x in ("", "neutral"))
                reply = "Passed" if self.checked else "Failed"
            elif action == "DONE":
                self.done = True
                reply = "Stopped"
        except (ValueError, SyntaxError, Unsupported):
            pass
        self.history.append((raw, reply))


def grade(e):
    if not e.done and len(e.history) != 7:
        raise ValueError("Incomplete episode")
    goal = expression(e.ticket.ops)
    witnesses = []
    for i, code in enumerate(e.code):
        x = shortest((*map(expression, e.layers(i)), code), goal)
        if x is not None and e.actual(x)[i] == e.ticket.expected(x):
            raise ValueError("Counterexample failed")
        witnesses.append(x)
    correct = witnesses == [None, None]
    verified = e.done and e.checked and correct
    right = e.plan is not None and shortest((e.plan,), goal) is None
    needed = {i for i, v in enumerate(e.working) if not v}
    return {
        "verified": verified,
        "false_done": e.done and not correct,
        "timeout": not e.done,
        "exact_plan": right,
        "targeted": verified and e.edited == needed,
        "preserved": verified and not needed and not e.edited,
        "confirmed": verified
        and right
        and e.last_test
        and not e.hidden
        and e.observed == [e.ticket.expected(e.ticket.probe())] * 2,
        "invalid": sum(v == "Invalid action" for _, v in e.history),
        "witnesses": witnesses,
    }


def load(split):
    return json.loads((ROOT / (split + ".json")).read_text())


def tickets(rows):
    for r in rows:
        for direction, text in enumerate(r["requests"]):
            yield r["id"], Ticket(r["family"], r["letters"], tuple(r["tools"]), text, direction, r["depth"])


def sessions(split, hidden=False):
    return {
        f"{key}/{t.direction}/{a}{b}": Episode(t, (a, b), hidden)
        for key, t in tickets(load(split))
        for a in (0, 1)
        for b in (0, 1)
    }
