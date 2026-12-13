import unittest

from .trials import compare, demo, winners


class TrialTests(unittest.TestCase):
    def test_retry_changes_winner_and_includes_failures(self):
        one = compare(demo(), 1)
        two = compare(demo(), 2)
        self.assertEqual(winners(one, 80), [("Finch", "high")])
        self.assertEqual(winners(two, 80), [("Finch", "low")])
        self.assertEqual(two["Finch", "low"]["cents"], 42)
        self.assertEqual(two["Finch", "low"]["solved"], 8)
        self.assertEqual(winners(two, 90), [("Heron", "low")])

    def test_deadline_ties_and_missing_data(self):
        self.assertEqual(winners(compare(demo(), 2, 30), 80), [])
        s = compare(demo(), 1)
        s["Heron", "high"]["cents"] = 80
        self.assertEqual(len(winners(s, 80)), 2)
        with self.assertRaises(ValueError):
            compare(demo()[1:], 2)
        with self.assertRaises(ValueError):
            compare(demo() + demo()[:1], 2)
        with self.assertRaises(ValueError):
            compare(demo()[:-1], 2)
