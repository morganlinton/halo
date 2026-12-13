import json
import unittest

from .overlap import audit, compare, tokens
from .workflows import HERE


class Overlap(unittest.TestCase):
    def test_normalization_detects_copy(self):
        left = {"metric": {tokens("First try, passed?")}}
        right = {"metric": {tokens("FIRST TRY passed"), tokens("all attempts")}}
        row = compare(left, right)["metric"]
        self.assertEqual((row["exact_matches"], row["right_at_least_0_8"]), (1, 1))

    def test_published_counts_and_separation(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "overlap.json").read_text()))
        for fields in report.values():
            for row in fields.values():
                self.assertEqual(row["exact_matches"], 0)
