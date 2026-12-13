import json
import unittest
from pathlib import Path

from .ask import ask
from .probe import choose, retain, signatures, winner


class Probe(unittest.TestCase):
    def test_split_and_reject(self):
        votes = {"a": (1, 2, 2), "b": (1, 2, 3), "c": (1, 3, 4)}
        self.assertEqual(choose(votes), 2)
        self.assertEqual(choose(votes, [2]), 1)
        self.assertIsNone(winner(retain(votes, 2, 9), {}))

    def test_same_behavior_votes_together(self):
        answers = {
            "a": "SELECT cost2 FROM repeat_draws",
            "b": "SELECT cost2+0 FROM repeat_draws",
            "c": "SELECT ok1 FROM switch_draws",
            "bad": "SELECT load_extension('x') FROM repeat_draws",
            "null": "SELECT 1/0 FROM switch_draws",
            "aggregate": "SELECT max(cost1) FROM repeat_draws",
        }
        _, votes = signatures("at most 500", answers)
        self.assertEqual(set(votes), {"a", "b", "c"})
        self.assertEqual(winner(votes, answers), "a")

    def test_example(self):
        obj = json.loads(Path(__file__).with_name("example.json").read_text())
        row = ask(**obj, value=None)["attempts_as_pass_then_tokens"]
        value = (1 - row["opening"][0]) * row["same_agent_backup"][1]
        self.assertEqual(ask(**obj, value=value)["candidate"], obj["candidates"]["two"])
        self.assertIsNone(ask(**obj, value=-1)["candidate"])
