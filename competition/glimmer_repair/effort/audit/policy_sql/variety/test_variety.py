import unittest

from . import check, data, score
from .design import ledger


class Variety(unittest.TestCase):
    def test_gold_and_copy(self):
        check.verify()
        self.assertEqual(
            ledger((0, 1740), (1, 870)), [2700, 2700, 2610, 2610, False, True, True, False, -910, 2490, 870, 1740]
        )

    def test_complete(self):
        rows = {r["id"]: {"passed": True, "counts": {"correct": 20}} for r in data.prompts()}
        self.assertEqual(len(rows), 48)
        rows["fresh/0/0/0/1"]["passed"] = False
        self.assertEqual(score.summary(rows)["pairs"], 11)
