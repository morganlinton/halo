import tempfile
import unittest
from pathlib import Path

from ..evaluate import score
from .keys import generate


class KeyPractice(unittest.TestCase):
    def test_opposite_units_are_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "practice"
            tasks = generate(root)
            self.assertEqual(len(tasks), 24)
            self.assertEqual(tasks, generate(Path(tmp) / "again"))
            gold = score(root, tasks, {t["id"]: t["sql"] for t in tasks})
            self.assertEqual(gold["summary"]["answerable_pair_accuracy"]["correct"], 12)
            wrong = score(root, tasks, {t["id"]: tasks[i ^ 1]["sql"] for i, t in enumerate(tasks)})
            self.assertEqual(wrong["summary"]["failures"], {"wrong_result": 24})
            for row in wrong["details"]:
                self.assertEqual(row["failed_fixtures"], ["shared", "multiple"])
