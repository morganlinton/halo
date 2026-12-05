"""Small logs that give distinct values for seven common engineering metrics."""

from itertools import combinations_with_replacement

from ..run import STATES

FOUR = ((1, 0), (1, 0), (2, 0))
SIX = ((1, 0), (2, 0), (0, 0))
COSTS = (2, 3, 5, 7, 11, 13)


def patterns(n):
    for size in range(1, n + 1):
        for v in combinations_with_replacement((*STATES[1:], STATES[0]), size):
            if sum(a or 3 for a, _ in v) == n:
                yield v


def history(repo, pattern, extra=False):
    rows = []
    for i, (first, accepted) in enumerate(pattern):
        for j in range(1, (first or 3) + 1):
            ok = int(first == j)
            rows.append((repo, "Finch", "low", f"issue-{i}", j, ok, ok * accepted, COSTS[len(rows)]))
    if extra:
        rows.extend((repo, "Finch", "high", "issue-0", j, 0, 0, 17) for j in (1, 2, 3))
        rows.append((repo + "-archive", "Finch", "low", "issue-0", 1, 1, 1, 19))
    return rows
