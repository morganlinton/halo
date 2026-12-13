import unittest
from collections import defaultdict

from .stress import simulate


class Stress(unittest.TestCase):
    def test_contract(self):
        rows = simulate("demo", 7)
        self.assertEqual(rows, simulate("demo", 7))
        self.assertNotEqual(rows, simulate("demo", 8))
        tickets = defaultdict(list)
        for project, model, effort, ticket, n, passed, approved, cents in rows:
            self.assertGreater(cents, 0)
            self.assertLessEqual(approved, passed)
            tickets[project, model, effort, ticket].append((n, passed))
        for history in tickets.values():
            history.sort()
            self.assertEqual([r[0] for r in history], list(range(1, len(history) + 1)))
            self.assertLessEqual(len(history), 3)
            self.assertFalse(any(passed for _, passed in history[:-1]))
            self.assertTrue(history[-1][1] or len(history) == 3)
