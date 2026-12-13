import unittest

from .decision import classify


class Decisions(unittest.TestCase):
    def test_top_sets(self):
        gold = [["a", "high", 2], ["b", "low", 1], ["c", "low", None]]

        def check(values, low=False):
            return classify(gold, {"rows": [[*r[:2], v] for r, v in zip(gold, values, strict=True)]}, low)

        self.assertEqual(check([9, 8, None]), "exact")
        self.assertEqual(check([1, 1, None]), "tie changed")
        self.assertEqual(check([1, 2, None], True), "disjoint")
        self.assertEqual(check([None] * 3), "availability changed")
        self.assertEqual(check(["2", 1, None]), "unusable")
        for rows in (gold[:-1], gold + gold[:1], [["unknown", "low", 1]]):
            self.assertEqual(classify(gold, {"rows": rows}, True), "unusable")


class Distinctions(unittest.TestCase):
    def test_identical_requires_success_and_multiplicity(self):
        from .distinctions import indistinguishable  # noqa: PLC0415

        a = {"columns": 1, "rows": [[1], [2], [2]]}
        b = {"columns": 1, "rows": [[2], [1], [2]]}
        self.assertTrue(indistinguishable([a], [b]))
        self.assertFalse(indistinguishable([a], [{"columns": 1, "rows": [[1], [2]]}]))
        self.assertFalse(indistinguishable([{"error": "invalid_sql"}], [{"error": "invalid_sql"}]))
