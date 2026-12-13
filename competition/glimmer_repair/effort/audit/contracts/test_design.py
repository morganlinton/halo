import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from . import data, fixtures


class Design(unittest.TestCase):
    def test_oracles(self):
        for quiz, layouts in [(True, data.QUIZ), (False, data.TRAIN)]:
            for i, layout in enumerate(layouts):
                with TemporaryDirectory() as tmp:
                    self.assertEqual(len(fixtures.suite(Path(tmp), layout, i, quiz)), 18)

    def test_match(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "build"
            data.build(root)
            arms = [data.read(root / (a + ".jsonl")) for a in data.ARMS]
            self.assertEqual([len(a) for a in arms], [384] * 3)
            test = {p["messages"][0]["content"].splitlines()[-1] for p in data.prompts()}
            for group in zip(*arms, strict=True):
                self.assertEqual(len({str(r["messages"][:-1]) for r in group}), 1)
                self.assertEqual(len({re.sub(r"/\*.*?\*/ ", "", r["messages"][-1]["content"]) for r in group}), 1)
                self.assertNotIn(group[0]["messages"][0]["content"].splitlines()[-1], test)
