"""Find a shortest distinguishing input for compositions of literal Python string operations."""

import ast
from collections import deque
from functools import lru_cache
from itertools import count


class Unsupported(ValueError):
    pass


def operation(expr):
    node = ast.parse(expr, mode="eval").body
    if isinstance(node, ast.Name) and node.id == "x":
        return ()
    if not (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "x"
        and not node.keywords
    ):
        raise Unsupported(expr)
    method = node.func.attr
    arity = {"removeprefix": 1, "removesuffix": 1, "replace": 2}.get(method)
    if arity != len(node.args) or not all(isinstance(a, ast.Constant) and isinstance(a.value, str) for a in node.args):
        raise Unsupported(expr)
    old = node.args[0].value
    if not old:
        if method == "replace":
            raise Unsupported("Empty replacement pattern")
        return ()
    return ((method, old, node.args[1].value if arity == 2 else ""),)


def advance(op, pending, char):
    method, old, new = op
    if pending is None:
        return None, char
    text = pending + char
    if method == "removeprefix":
        if text == old:
            return None, ""
        return (text, "") if old.startswith(text) else (None, text)
    if method == "replace" and text == old:
        return "", new
    # A suffix removal must retain even a full match until the input ends.
    cut = 0
    while not old.startswith(text[cut:]):
        cut += 1
    return text[cut:], text[:cut]


def feed(ops, state, text, finish=False):
    after = []
    for op, pending in zip(ops, state, strict=True):
        chunks = []
        for char in text:
            pending, output = advance(op, pending, char)
            chunks.append(output)
        if finish and pending and not (op[0] == "removesuffix" and pending == op[1]):
            chunks.append(pending)
        text = "".join(chunks)
        after.append(pending)
    return tuple(after), text


def alphabet(ops):
    chars = set("".join(old + new for _, old, new in ops))
    # Two fresh symbols can distinguish any two characters outside the literals.
    extra = (chr(i) for i in count(65) if chr(i) not in chars)
    return sorted(chars | {next(extra), next(extra)})


@lru_cache(maxsize=16384)
def shortest(actual, expected):
    """Return None for equivalence, otherwise a shortest counterexample (possibly empty)."""
    left = tuple(op for expr in actual for op in operation(expr))
    right = operation(expected)
    chars = alphabet(left + right)
    queue = deque([("", ("",) * len(left), ("",) * len(right), "", "")])
    seen = set()
    while queue:
        word, a, b, x, y = queue.popleft()
        if x + feed(left, a, "", True)[1] != y + feed(right, b, "", True)[1]:
            return word
        # After cancelling equal emitted output the residual is determined by the
        # two final flush strings. Thus an agreeing state pair need only expand once.
        if (a, b) in seen:
            continue
        seen.add((a, b))
        cut = min(len(x), len(y))
        for char in chars:
            aa, u = feed(left, a, char)
            bb, v = feed(right, b, char)
            queue.append((word + char, aa, bb, x[cut:] + u, y[cut:] + v))
    return None
