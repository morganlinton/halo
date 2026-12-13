import tempfile
import unittest
from pathlib import Path

from ....evaluate import execute
from ..cell.field import grade
from . import design as d
from . import fixtures as f
from .language import compile_query


class Policy(unittest.TestCase):
    def test_reject_non_projections(self):
        for text in [
            "SELECT cost1 FROM logs",
            "SELECT cost1 FROM repeat_draws; DELETE FROM logs",
            "SELECT load_extension(1) FROM switch_draws",
            "SELECT (SELECT 1) FROM repeat_draws",
            "SELECT ok1,ok2 FROM repeat_draws",
            "SELECT cost1 FROM repeat_draws WHERE ok1",
            "SELECT sum(cost1) FROM repeat_draws",
        ]:
            with self.assertRaises(ValueError):
                compile_query(d.TEST[0], text)

    def test_cases(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i, schema in enumerate(d.TRAIN):
                f.suite(root, schema, "train" + str(i), f.synthetic(i), False)
            for i, schema in enumerate(d.TEST):
                tests = f.suite(root, schema, str(i), f.synthetic(59771))
                for mode in d.MODES:
                    for j in range(0, 16, 2):
                        self.assertEqual({g[mode][j] == g[mode][j + 1] for _, g in tests}, {True, False}, (mode, j))
                    sql = compile_query(schema, d.target(schema, mode, d.QUIZ[12][-1], "projection"))
                    self.assertEqual(grade(execute([tests[0][0]], sql)[0], tests[0][1][mode][12])[0], "correct")

    def test_hand_calculation(self):
        first = [[(0, 100), (1, 300)]]
        second = [[(1, 40), (1, 80)]]
        self.assertEqual(f.truth([first, second], "switch_draws", True)[2], (230, 60))
        self.assertEqual(f.truth([first, second], "repeat_draws", True)[2], (350, 60))

    def test_summary_requires_both_phrasings(self):
        from .score import summary  # noqa: PLC0415

        details = {p["id"]: {"passed": True, "counts": {"correct": 16}} for p in d.prompts("raw")}
        self.assertEqual(summary(details, "policy")["pairs"], 32)
        details["policy/0/1/15/1"]["passed"] = False
        result = summary(details, "policy")
        self.assertEqual(result["pairs"], 31)
        self.assertEqual(len(result["strict"]), 7)

    def test_same_policy_and_distinct_prompts(self):
        raw = d.prompts("raw")
        projection = d.prompts("projection")
        self.assertEqual(len({r["id"] for r in raw}), 128)
        for a, b in zip(raw, projection, strict=True):
            self.assertEqual(a["id"], b["id"])
            self.assertEqual(
                a["messages"][0]["content"].splitlines()[-1], b["messages"][0]["content"].splitlines()[-1]
            )
        self.assertEqual(
            compile_query(d.TEST[0], "select cost1 from switch_draws;"),
            d.target(d.TEST[0], "switch_draws", "cost1", "raw"),
        )
