import json
import tempfile
import unittest
from pathlib import Path

from ...evaluate import grade, score
from ..grade import rows
from .report import answers, checked, stability


class Audit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "quiz"
        self.tasks = checked(self.root)

    def test_references(self):
        result = score(self.root, self.tasks, {t["id"]: t["sql"] for t in self.tasks})
        self.assertEqual(result["summary"]["answerable_pair_accuracy"]["correct"], 10)
        self.assertIn(None, next(t for t in self.tasks if t["id"] == "spend-0")["answers"])

    def test_swap(self):
        for left, right in zip(self.tasks[::2], self.tasks[1::2], strict=True):
            status, _, valid, failed = grade(self.root, left, right["sql"])
            self.assertTrue(valid)
            self.assertEqual(status, "wrong_result")
            self.assertNotIn("log0", failed)
            self.assertTrue(failed)

    def test_prompts(self):
        for mode in ("plain", "worked"):
            for r, t in zip(rows(self.root / (mode + ".jsonl")), self.tasks, strict=True):
                self.assertEqual(set(r), {"id", "messages"})
                self.assertEqual(len(r["messages"]), 1)
                text = r["messages"][0]["content"]
                self.assertTrue(text.endswith(t["question"]))
                self.assertNotIn(t["sql"], text)

    def test_duplicate(self):
        p = self.root / "bad"
        p.write_text((json.dumps({"id": "routing-0", "output": "SELECT 1"}) + "\n") * 20)
        with self.assertRaises(ValueError):
            answers(self.tasks, p)

    def test_seed_agreement(self):
        group = {
            f"{arm}-{seed}": {"solved": ["a", str(seed)]} for arm in ("vanilla", "paired") for seed in range(41, 44)
        }
        self.assertEqual(stability(group)["paired"], {"all": ["a"], "variable": ["41", "42", "43"]})
