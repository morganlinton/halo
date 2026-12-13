import tempfile
import unittest
from pathlib import Path

from ..witness.scope_score import read
from .data import ARMS, build, prompts
from .design import TEST, TOPICS, choices, oracle
from .score import combined_sql, first_failure, fixtures, summarize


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

    def test_independent_sql_and_composition(self):
        with tempfile.TemporaryDirectory() as tmp:
            suites = fixtures(Path(tmp))
            self.assertEqual([len(v) for v in suites.values()], [97, 97, 97, 97, 48])
            for i in range(4):
                suite = suites[str(i)]
                for name in [*TOPICS, "compose0", "compose1", "compose2"]:
                    self.assertTrue(any(g[f"{i}/{name}/0"] != g[f"{i}/{name}/1"] for _, g in suite))
            sql = combined_sql(TEST[1], True)[0][0]
            self.assertIsNone(first_failure(suites["1"], "1/compose0/0", sql))
            self.assertIsNotNone(first_failure(suites["1"], "1/compose0/1", sql))
            scores = summarize({r["id"]: None for r in prompts()})
            self.assertEqual([scores[k]["pairs"] for k in ("familiar", "composed", "regression")], [24, 12, 10])
