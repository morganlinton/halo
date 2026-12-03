"""Synthetic matched coding trials. No provider measurements or real code are used."""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Attempt:
    issue: str
    model: str
    effort: str
    attempt: int
    cents: int
    seconds: int
    passed: bool


def compare(rows, attempt_limit, deadline=None):
    """Summarize a fixed retry policy with all failed work charged."""
    if attempt_limit < 1 or (deadline is not None and deadline < 1):
        raise ValueError("Invalid policy")
    groups = {}
    for r in rows:
        if r.cents < 0 or r.seconds <= 0 or r.attempt < 1 or type(r.passed) is not bool:
            raise ValueError("Invalid trial")
        groups.setdefault((r.model, r.effort), {}).setdefault(r.issue, []).append(r)
    if not groups or len({frozenset(g) for g in groups.values()}) != 1:
        raise ValueError("Every setting needs the same issue set")
    result = {}
    for setting, issues in groups.items():
        solved = cost = seconds = attempts = 0
        for runs in issues.values():
            runs.sort(key=lambda r: r.attempt)
            if [r.attempt for r in runs] != list(range(1, len(runs) + 1)) or any(r.passed for r in runs[:-1]):
                raise ValueError("Missing, repeated or post-success attempt")
            if len(runs) < attempt_limit and not runs[-1].passed:
                raise ValueError("Missing outcome under the requested retry policy")
            elapsed = 0
            for r in runs[:attempt_limit]:
                if deadline is not None and elapsed >= deadline:
                    break
                elapsed += r.seconds
                seconds += r.seconds
                cost += r.cents
                attempts += 1
                solved += int(r.passed and (deadline is None or elapsed <= deadline))
        result[setting] = {
            "issues": len(issues),
            "solved": solved,
            "cents": cost,
            "seconds": seconds,
            "attempts": attempts,
        }
    return result


def winners(summary, minimum_percent):
    """Return every lowest spend setting meeting the coverage floor on matched issues."""
    if not 0 <= minimum_percent <= 100:
        raise ValueError("Invalid coverage floor")
    eligible = {
        k: v["cents"] for k, v in summary.items() if Fraction(v["solved"], v["issues"]) * 100 >= minimum_percent
    }
    return sorted(k for k, v in eligible.items() if v == min(eligible.values()))


def demo():
    # Ten identical issues for each setting. Failures get one retry.
    rows = []
    for model, effort, first, recovered, price, duration in (
        ("Finch", "low", 6, 2, 3, 20),
        ("Finch", "high", 8, 1, 8, 60),
        ("Heron", "low", 7, 2, 6, 35),
        ("Heron", "high", 9, 1, 16, 90),
    ):
        for i in range(10):
            issue = f"fix-{i + 1:02d}"
            rows.append(Attempt(issue, model, effort, 1, price, duration, i < first))
            if i >= first:
                rows.append(Attempt(issue, model, effort, 2, price, duration, i < first + recovered))
    return rows
