"""Exact two-queue routing under fixed per-item prices and known success probabilities."""

import re
from itertools import product


def optimize(counts, plans, cap):
    """Try every integer split. Break equal yield by lower cost, then fewer A assignments."""
    if len(counts) != 2 or len(plans) != 2 or any(len(p) != 2 for p in plans):
        raise ValueError("Expected two queues and two plans")
    if any(type(x) is not int or x < 0 for x in (*counts, cap)):
        raise ValueError("Nonnegative integer counts and cap required")
    if any(type(c) is not int or c < 0 or type(p) is not int or not 0 <= p <= 100 for plan in plans for c, p in plan):
        raise ValueError("Use whole dollars and integer percentages")
    best = None
    for a in product(*(range(n + 1) for n in counts)):
        b = tuple(n - x for n, x in zip(counts, a, strict=True))
        cost = yield100 = 0
        for allocation, plan in zip((a, b), plans, strict=True):
            for n, (price, probability) in zip(allocation, plan, strict=True):
                cost += n * price
                yield100 += n * probability
        if cost > cap:
            continue
        rank = (yield100, -cost, -sum(a), a)
        if best is None or rank > best[0]:
            best = (rank, {"A": a, "B": b, "cost": cost, "expected": yield100 / 100})
    return best[1] if best else None


def from_display(lines):
    def numbers(text):
        return tuple(map(int, re.findall(r"\d+", text)))

    n, m, cap = numbers(lines[0])
    plans = []
    for line in lines[1:]:
        c, p, d, q = numbers(line)
        plans.append(((c, p), (d, q)))
    return optimize((n, m), plans, cap)
