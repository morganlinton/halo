import unittest

from .score import summarize, verdict


class Scores(unittest.TestCase):
    def test_both_must_pass_every_fixture(self):
        d = {f"new/0/6/{s}": {"counts": {"correct": 18 - s}} for s in (0, 1)}
        self.assertEqual(summarize(d)["pairs"], 0)
        d["new/0/6/1"]["counts"]["correct"] = 18
        self.assertEqual(summarize(d)["novel"], 1)

    def test_control_and_regression(self):
        scores = {
            f"{a}-{s}": {"pairs": int(a == "contract")}
            for a in ("direct", "neutral", "contract")
            for s in (41, 42, 43)
        }
        dev = dict.fromkeys(scores, 2)
        dev["selected"] = 3
        self.assertTrue(verdict(scores, dev)["promising"])
        self.assertTrue(verdict(scores, dev)["development_regression"]["contract"])
        scores["direct-41"]["pairs"] = 3
        self.assertFalse(verdict(scores, dev)["promising"])
