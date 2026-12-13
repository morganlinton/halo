"""Small, bounded Python expression interpreter and observable repair session."""

import ast
import functools
import operator

from ...work import SYSTEM

OPS = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.In: lambda a, b: a in b,
    ast.NotIn: lambda a, b: a not in b,
}
METHODS = {"count", "startswith", "endswith", "lstrip", "rstrip", "strip", "find", "rfind", "index"}
ERRORS = (ValueError, TypeError, IndexError, SyntaxError, ZeroDivisionError, OverflowError)


def interpret(n, s):
    get = functools.partial(interpret, s=s)
    if isinstance(n, ast.Name) and n.id == "s":
        return s
    if isinstance(n, ast.Constant) and type(n.value) in (int, str, bool):
        return n.value
    if isinstance(n, ast.UnaryOp):
        if isinstance(n.op, ast.Not):
            return not get(n.operand)
        if isinstance(n.op, ast.USub):
            return -get(n.operand)
    if isinstance(n, ast.BoolOp):
        value = get(n.values[0])
        for child in n.values[1:]:
            if bool(value) != isinstance(n.op, ast.And):
                return value
            value = get(child)
        return value
    if isinstance(n, ast.Compare):
        a = get(n.left)
        for op, child in zip(n.ops, n.comparators, strict=True):
            b = get(child)
            if type(op) not in OPS:
                raise ValueError("Unsupported comparison")
            if not OPS[type(op)](a, b):
                return False
            a = b
        return True
    if isinstance(n, ast.BinOp):
        a, b = get(n.left), get(n.right)
        if type(a) is int and type(b) is int:
            if isinstance(n.op, ast.Add):
                return a + b
            if isinstance(n.op, ast.Sub):
                return a - b
            if isinstance(n.op, ast.FloorDiv):
                return a // b
    if isinstance(n, ast.Subscript):
        value = get(n.value)
        if isinstance(value, str):
            return value[get(n.slice)]
    if isinstance(n, ast.Slice):
        return slice(*(get(v) if v is not None else None for v in (n.lower, n.upper, n.step)))
    if isinstance(n, ast.Call) and len(n.args) == 1 and not n.keywords:
        arg = get(n.args[0])
        if isinstance(n.func, ast.Name) and n.func.id == "len" and isinstance(arg, str):
            return len(arg)
        if isinstance(n.func, ast.Attribute) and n.func.attr in METHODS:
            value = get(n.func.value)
            if isinstance(value, str) and isinstance(arg, str):
                return getattr(value, n.func.attr)(arg)
    raise ValueError("Unsupported expression")


@functools.lru_cache(maxsize=2048)
def parse(code):
    if len(code) > 180 or not code.isascii() or not code.isprintable():
        raise ValueError("Invalid expression")
    node = ast.parse(code, mode="eval").body
    if sum(1 for _ in ast.walk(node)) > 80:
        raise ValueError("Expression too large")
    allowed = (
        ast.Name,
        ast.Load,
        ast.Constant,
        ast.UnaryOp,
        ast.Not,
        ast.USub,
        ast.BoolOp,
        ast.And,
        ast.Or,
        ast.Compare,
        *OPS,
        ast.BinOp,
        ast.Add,
        ast.Sub,
        ast.FloorDiv,
        ast.Subscript,
        ast.Slice,
        ast.Call,
        ast.Attribute,
    )
    for item in ast.walk(node):
        if not isinstance(item, allowed):
            raise ValueError("Unsupported syntax")
        if isinstance(item, ast.Name) and item.id not in ("len", "s"):
            raise ValueError("Unknown name")
        if isinstance(item, ast.Attribute) and item.attr not in METHODS:
            raise ValueError("Unknown method")
        if isinstance(item, ast.Call) and (
            len(item.args) != 1
            or not (isinstance(item.func, ast.Attribute) or isinstance(item.func, ast.Name) and item.func.id == "len")
        ):
            raise ValueError("Unknown call")
    return node


@functools.lru_cache(maxsize=100000)
def output(code, x):
    try:
        value = interpret(parse(code), x)
        return value if type(value) is bool else None
    except ERRORS:
        return None


class Session:
    def __init__(self, pair, target, start):
        self.hidden = False
        self.pair = pair
        self.target = target
        self.code = self.start = start.code
        self.history = []
        self.tests = []
        self.edits = 0
        self.done = self.checked = False

    def messages(self):
        history = "\n".join(f"{a} -> {v}" for a, v in self.history)
        request = "The policy description is withheld." if self.hidden else self.target.text
        prompt = f"""Finish this CI ticket. {request}
s is a nonempty status string, oldest first. {self.pair.alphabet} mean {self.pair.meanings}, respectively.
def flag(s):
    return {self.code}
The starter passed CHECK, which tests only single events. Invent an input that distinguishes the requirement from a plausible mistake. Predict the required Boolean before seeing the output. Fix only broken code. Test the final version and run CHECK before DONE.
Return exactly one action per turn:
TEST trace True or TEST trace False (replace trace with 1 to 12 unquoted status letters)
PATCH expression (replace the return expression)
CHECK
DONE
Use Python s, literals, indexing, slices, comparisons, in, not, and, or, integer + - //, len and one-argument string methods count, startswith, endswith, strip, lstrip, rstrip, find, rfind, index. No explanation.
History
{history}
Actions left {7 - len(self.history)}."""
        return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]

    def step(self, raw):
        if self.done or len(self.history) >= 7:
            raise ValueError("Episode ended")
        parts = raw.split()
        reply = "Invalid action"
        if len(parts) == 3 and parts[0] == "TEST" and parts[2] in ("True", "False"):
            x = parts[1]
            if len(x) <= 12 and set(x) <= set(self.pair.alphabet):
                actual = output(self.code, x)
                self.tests.append((self.edits, x, parts[2] == "True", actual))
                reply = f"Observed {actual}" if actual is not None else "Execution failed"
        elif raw.startswith("PATCH "):
            expr = raw[6:].strip()
            if all(output(expr, x) is not None for x in self.pair.alphabet):
                self.code = expr
                self.edits += 1
                self.checked = False
                reply = "Saved"
        elif raw == "CHECK":
            self.checked = all(output(self.code, x) == self.target.accepts(x) for x in self.pair.alphabet)
            reply = "Passed" if self.checked else "Failed"
        elif raw == "DONE":
            self.done = True
            reply = "Stopped"
        self.history.append((raw, reply))
