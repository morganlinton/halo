import unittest
from collections import Counter

from . import data, score


class Verifier(unittest.TestCase):
    def test_train(self):
        rows = data.training()
        self.assertEqual([len(rows[k]) for k in data.ARMS], [576, 288, 288])
        self.assertEqual(sum(r["messages"][2] == r["messages"][5] for r in rows["twin"]), 144)
        texts = [r["messages"][1]["content"] for r in rows["single"]]
        self.assertEqual(len(set(texts)), 576)
        self.assertFalse(set(texts) & {q["content"] for _, q, _ in data.fresh()})
        for k in ("twin", "shuffled"):
            self.assertEqual(Counter(texts), Counter(r["messages"][i]["content"] for r in rows[k] for i in (1, 4)))

    def test_all_or_nothing(self):
        answers = {k: str(v) for k, _, v in data.fresh()}
        self.assertEqual(score.quiz(answers)["pairs"], 64)
        answers[next(iter(answers))] = "It is 1"
        result = score.quiz(answers)
        self.assertEqual((result["pairs"], result["invalid"], result["correct"]), (63, 1, 511))
        self.assertEqual(score.number(" -13\n"), -13)
        self.assertIsNone(score.number("1.0"))
