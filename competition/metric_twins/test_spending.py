"""Regression checks for the fixed spending experiment and quiz seal."""

import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from .evaluate import cohort, reference
from .questions import messages
from .spending import generate, verify


class SpendingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name) / "spending"
        generate(cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_partitions_and_chat_exposure(self):
        train, dev, test = [cohort(self.root, name) for name in ("train", "dev", "test")]
        self.assertEqual([len(train), len(dev), len(test)], [144, 16, 48])
        for field in ("group", "pair", "schema_family", "template_family", "schema", "question"):
            parts = [{task[field] for task in split} for split in (train, dev, test)]
            self.assertEqual(len(set.union(*parts)), sum(map(len, parts)))
        for field in ("product", "start_inclusive"):
            parts = [{task["contract"][field] for task in split} for split in (train, dev, test)]
            self.assertEqual(len(set.union(*parts)), sum(map(len, parts)))

        pairs = {messages(t)[0]["content"]: t["pair"] for t in train}
        exposure = Counter((messages(t)[0]["content"], t["sql"]) for t in train)
        for arm, length in (("vanilla", 2), ("paired", 4)):
            actual = Counter()
            for line in (self.root / f"{arm}.jsonl").read_text().splitlines():
                chat = json.loads(line)["messages"]
                self.assertEqual(len(chat), length)
                self.assertEqual(len({pairs[turn["content"]] for turn in chat[::2]}), 1)
                actual.update((q["content"], a["content"]) for q, a in zip(chat[::2], chat[1::2], strict=True))
            self.assertEqual(actual, exposure)

    def test_training_receipt_contrast(self):
        twins = cohort(self.root, "train")[:2]
        for index, amounts in ((0, [3532, 3532]), (1, [23635, 42060]), (3, [0, 0])):
            self.assertEqual(
                [reference(self.root / t["fixtures"][index], t["sql"])["rows"][0][0] for t in twins],
                amounts,
            )

    def test_seal_detects_edited_quiz(self):
        path = self.root / "test.jsonl"
        original = path.read_bytes()
        try:
            path.write_bytes(original + b"\n")
            with self.assertRaisesRegex(ValueError, "test"):
                verify(self.root)
        finally:
            path.write_bytes(original)
        verify(self.root)
