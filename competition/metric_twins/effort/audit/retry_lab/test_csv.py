import io
import itertools
import unittest
from fractions import Fraction
from pathlib import Path

from .audit_csv import moments, report

EXAMPLE = Path(__file__).with_name("example.csv")


class RetryAudit(unittest.TestCase):
    def test_example_and_tie(self):
        row = report(io.StringIO(EXAMPLE.read_text()), 350)["agents"][0]
        self.assertEqual(row["extra_tokens_per_incoming_task"], 75)
        self.assertEqual(row["equal_task_rescue"], 1 / 6)
        self.assertEqual(row["pooled_rescue"], 4 / 14)
        self.assertTrue(row["decision_changes"])
        self.assertEqual(row["pooled_rate_decision"], "retry")
        self.assertEqual(report(io.StringIO(EXAMPLE.read_text()), 450)["agents"][0]["equal_task_decision"], "stop")

    def test_matches_explicit_ordered_draws(self):
        for size in range(2, 7):
            for flags in itertools.product((0, 1), repeat=size):
                attempts = [(ok, 31 + i * i) for i, ok in enumerate(flags)]
                draws = list(itertools.permutations(attempts, 2))
                wins = sum((1 - a[0]) * b[0] for a, b in draws)
                cost = sum((1 - a[0]) * b[1] for a, b in draws)
                n = len(draws)
                self.assertEqual(moments(attempts), (n, Fraction(wins, n), Fraction(cost, n)))

    def test_no_silent_drops(self):
        for extra in ["Finch,cache,1,1,10", "Other,parser,1,0,10", "Finch,cache,5,,10", "Finch,cache,5,1,-1"]:
            with self.assertRaises(ValueError):
                report(io.StringIO(EXAMPLE.read_text() + extra), 350)
