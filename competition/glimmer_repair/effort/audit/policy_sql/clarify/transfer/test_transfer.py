import unittest

from .check import check
from .design import ledger, prompts
from .score import aggregate


class Transfer(unittest.TestCase):
    def test_budget_and_rules(self):
        rows = prompts()
        self.assertEqual(len({r["id"] for r in rows}), 192)
        for i in range(64):
            questions = {
                rows[i + j]["messages"][0]["content"].split("Now answer this request. ")[1] for j in (0, 64, 128)
            }
            self.assertEqual(len(questions), 1)
        self.assertEqual(ledger((0, 4000), (1, 35))[6:8], [35, 4035])
        self.assertEqual(ledger((1, 4000), (1, 35))[12:], [True, True, 35, 4000])
        self.assertTrue(check())

    def test_declines(self):
        rows = {
            f"transfer/0/0/{i}/{w}": {"vote": "0", "active": None, "eligible": ["0"], "random": ["0"] * 64}
            for i in range(2)
            for w in range(2)
        }
        scores = aggregate(rows, {k: {"0"} for k in rows}, list(rows))
        self.assertEqual(scores["vote"]["pairs"], 1)
        self.assertEqual(scores["active"]["declined"], 4)
        self.assertEqual(scores["lost_correct"], 4)
