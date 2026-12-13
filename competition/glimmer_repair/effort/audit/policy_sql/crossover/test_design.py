import tempfile
import unittest
from pathlib import Path

from .design import ledger, prompts, suite
from .score import summarize


class Crossover(unittest.TestCase):
    def test_bills(self):
        self.assertEqual(ledger((0, 3000), (0, 4000)), [7700, 7000, 7000, 7000, False, False, -7000, -7000])
        self.assertEqual(ledger((1, 6200), (0, 1)), [6200, 6200, 1, 0, True, False, 5799, -6201])
        self.assertEqual(ledger((1, 3100), (1, 3100)), [3100, 3100, 0, 0, True, True, 17800, 5800])
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(len(suite(Path(tmp))), 20)

    def test_swap(self):
        rows = {r["id"]: {"passed": True, "counts": {"correct": 20}} for r in prompts()}
        self.assertEqual(len(rows), 64)
        rows["raw/0/1/2/0"]["passed"] = False
        self.assertEqual(summarize(rows, "raw")["pairs"], 7)
        self.assertEqual(summarize(rows, "projection")["pairs"], 8)
