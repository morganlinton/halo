import tempfile
import unittest
from pathlib import Path

from .scope_practice import build
from .scope_score import read, score


class Scope(unittest.TestCase):
    def test_disjoint_quiz_and_matched_arms(self):
        with tempfile.TemporaryDirectory() as tmp:
            train, quiz = Path(tmp) / "practice", Path(tmp) / "quiz"
            build(train)
            build(quiz, True)
            tasks = read(train / "tasks.jsonl")
            held = read(quiz / "tasks.jsonl")
            self.assertEqual((len(tasks), len(held)), (24, 12))
            self.assertFalse({t["schema"] for t in tasks} & {t["schema"] for t in held})
            self.assertTrue(all(set(r) == {"id", "messages"} for r in read(quiz / "prompts.jsonl")))

            def turns(name):
                return sorted((m["role"], m["content"]) for r in read(train / name) for m in r["messages"])

            self.assertEqual(turns("vanilla.jsonl"), turns("paired.jsonl"))
            predictions = [{"id": t["id"], "output": tasks[0]["sql"]} for t in tasks[:2]]
            result = score(tasks[:2], predictions)
            self.assertEqual((result["correct"], result["pairs"]), (1, 0))
            self.assertEqual(result["fixture_passes"][tasks[1]["id"]], [True, False, False, True])
