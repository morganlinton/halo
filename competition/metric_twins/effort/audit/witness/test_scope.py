import tempfile
import unittest
from pathlib import Path

from .scope_practice import build
from .scope_report import contrast
from .scope_run import build as mix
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

    def test_gate_reports_swaps_and_rejects_regressions(self):
        old = {"scope": {"pairs": 2}, "alignment": False, "other_solved": ["a", "b"]}
        new = {"scope": {"pairs": 3}, "alignment": True, "other_solved": ["a", "c"]}
        change = contrast(old, new)
        self.assertTrue(change["meets_rule"])
        self.assertEqual(change["lost"], ["b"])
        self.assertEqual(change["gained"], ["c"])
        for update in ({"scope": {"pairs": 2}}, {"alignment": False}, {"other_solved": ["a"]}):
            self.assertFalse(contrast(old, new | update)["meets_rule"])

    def test_replacement_and_quiz_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            mix(root)
            ordinary = read(root / "mix/vanilla.jsonl")
            paired = read(root / "mix/paired.jsonl")
            prompts = read(root / "prompts.jsonl")
            self.assertEqual((len(ordinary), len(paired), len(prompts)), (192, 96, 32))
            users = {p["messages"][0]["content"] for p in prompts}

            def turns(rows):
                return sorted((m["role"], m["content"]) for row in rows for m in row["messages"])

            self.assertEqual(turns(ordinary), turns(paired))
            self.assertFalse(users & {v for role, v in turns(ordinary) if role == "user"})
