import unittest

from .design import simulate, truth
from .score import summarize


class Transfer(unittest.TestCase):
    def test_budget_boundary(self):
        self.assertEqual(simulate((0, 100000), (1, 50))[-2:], [100050, 1])
        self.assertEqual(simulate((0, 100001), (1, 50))[-2:], [100001, 0])
        self.assertEqual(truth([[[(1, 1)] * 2], [[(0, 5)] * 3]])[0], (1, 6))

    def test_four_answers_required(self):
        details = {f"{i}/{s}": {"all": {"correct": 64}, "history": {}} for i in range(8) for s in range(2)}
        details["1/1"]["all"]["correct"] = 63
        self.assertEqual(summarize(details)["pairs"], [1, 2, 3])
