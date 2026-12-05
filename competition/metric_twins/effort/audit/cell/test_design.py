import tempfile
import unittest
from pathlib import Path

from ..witness.scope_score import read
from .data import ARMS, build, prompts
from .design import TOPICS, choices, oracle


class Design(unittest.TestCase):
    def test_matching(self):
        for topic in range(len(TOPICS)):
            for side in (0, 1):
                for a, b, value in choices(topic, side):
                    self.assertEqual(
                        sum(x != y for r, s in zip(a, b, strict=True) for x, y in zip(r, s, strict=True)), 1
                    )
                    self.assertEqual(oracle(a)[topic], (value, value))
                    self.assertEqual(oracle(b)[topic][side], value)
                    self.assertNotEqual(oracle(b)[topic][1 - side], value)

    def test_identical_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "build"
            build(root)
            arms = [read(root / (a + ".jsonl")) for a in ARMS]
            self.assertEqual(len(arms[0]), 192)
            for a, b, c in zip(*arms, strict=True):
                self.assertEqual(a["messages"][1], b["messages"][1])
                self.assertEqual(a["messages"][1], c["messages"][1])
            self.assertEqual(len({p["id"] for p in prompts()}), 92)
            self.assertFalse(any("Example rows" in p["messages"][0]["content"] for p in prompts()))
