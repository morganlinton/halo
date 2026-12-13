"""CPU checks for the generated contrasts, split boundaries and isolated result grader."""

import json
import random
import tempfile
import unittest
from collections import Counter
from datetime import date
from pathlib import Path

from .evaluate import cohort, equivalent, execute, grade, score
from .generate import generate, make_case
from .harder_practice import build as build_harder_practice
from .questions import CLARIFICATIONS


class GlimmerRepairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.tasks = make_case(cls.root, "train", 0, random.Random(2), date(2026, 1, 1))
        cls.paths = [cls.root / name for name in cls.tasks[0]["fixtures"]]

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_accidental_match_then_divergence(self):
        left, right = self.tasks[:2]
        self.assertEqual(grade(self.root, right, left["sql"]), ("wrong_result", "sql", True, ["boundary"]))

    def test_six_hand_counted_boundary_results(self):
        # January orders 1, 11 and 13 include two shipped orders and one eventual return.
        # Orders 1 and 11 have four hoodie lines between them.
        wanted = (1, 2, 2, 4, 1 / 3, 1 / 2)
        for task, value in zip(self.tasks[:6], wanted, strict=True):
            with self.subTest(question=task["question"]):
                self.assertEqual(execute(self.paths[1:2], task["sql"])[0]["rows"], [[value]])

    def test_equivalent_sql_rewrite(self):
        rewrite = "SELECT COUNT(*) FROM orders WHERE strftime('%Y-%m',returned)='2026-01'"
        self.assertEqual(grade(self.root, self.tasks[1], rewrite)[0], "correct")

    def test_duplicate_rows(self):
        actual = execute(self.paths[:1], "SELECT 1 UNION ALL SELECT 1")[0]
        self.assertFalse(equivalent(actual, {"rows": [[1]], "columns": 1}, False))

    def test_order_only_when_requested(self):
        forward, reverse = (
            execute(self.paths[:1], f"SELECT 2 UNION ALL SELECT 1 ORDER BY 1 {direction}")[0]
            for direction in ("ASC", "DESC")
        )
        self.assertFalse(equivalent(reverse, forward, True))
        self.assertTrue(equivalent(reverse, forward, False))

    def test_empty_result_column_count(self):
        empty = execute(self.paths[:1], "SELECT 1, 2 WHERE 0")[0]
        self.assertFalse(equivalent(empty, {"rows": [], "columns": 1}, False))

    def test_query_and_resource_limits(self):
        for sql in ("", "-- no statement", "DELETE FROM orders", "ATTACH ':memory:' AS scratch", "SELECT 1; SELECT 2"):
            with self.subTest(sql=sql):
                self.assertEqual(execute(self.paths[:1], sql)[0]["error"], "invalid_sql")
        endless = "WITH RECURSIVE seq(n) AS (VALUES(1) UNION ALL SELECT n+1 FROM seq) SELECT SUM(n) FROM seq"
        self.assertEqual(execute(self.paths[:1], endless)[0]["error"], "query_limit")

    def test_missing_slot_and_false_clarifications(self):
        question = CLARIFICATIONS["date_basis"]
        for task, reason in (
            (self.tasks[0], "false_clarification"),
            (self.tasks[-2], "correct"),
            (self.tasks[-1], "wrong_slot"),
        ):
            self.assertEqual(grade(self.root, task, question)[0], reason)
        self.assertEqual(grade(self.root, self.tasks[-2], "Can you clarify?")[0], "wrong_slot")
        self.assertEqual(grade(self.root, self.tasks[-2], "SELECT 1")[0], "guessed_ambiguous")

    def test_missing_predictions_stay_in_denominator(self):
        result = score(self.root, self.tasks, {self.tasks[0]["id"]: self.tasks[0]["sql"]})["summary"]
        self.assertEqual(result["answerable_pair_accuracy"], {"correct": 0, "total": 3, "rate": 0})
        self.assertEqual(result["failures"], {"missing": 7})

    def test_splits_and_exposure(self):
        directory = self.root / "split_check"
        generate(directory, train_cases=4, dev_cases=2, test_cases=2)
        splits = [cohort(directory, s) for s in ("train", "dev", "test")]
        for key in ("schema_family", "template_family", "group", "pair", "question"):
            sets = [{t[key] for t in split if t[key]} for split in splits]
            self.assertEqual(sum(map(len, sets)), len(set.union(*sets)), key)
        exposure = []
        for arm in ("vanilla", "paired"):
            rows = [json.loads(line)["messages"] for line in (directory / (arm + ".jsonl")).read_text().splitlines()]
            exposure.append(
                Counter((p["content"], a["content"]) for row in rows for p, a in zip(row[::2], row[1::2], strict=True))
            )
        self.assertEqual(*exposure)
        self.assertEqual(sum(exposure[0].values()), len(splits[0]))

    def test_whole_receipts_include_nonboot_items(self):
        root = self.root / "harder"
        build_harder_practice(root)
        whole, boots = cohort(root, "dev")[:2]
        self.assertEqual(grade(root, whole, boots["sql"]), ("wrong_result", "sql", True, ["boundary"]))
        self.assertEqual(grade(root, whole, whole["sql"])[0], "correct")

    def test_reproducible_seed(self):
        for name in ("a", "b"):
            generate(self.root / name, train_cases=1, dev_cases=1, test_cases=1)
        for file in (self.root / "a").rglob("*"):
            if file.is_file():
                self.assertEqual(file.read_bytes(), (self.root / "b" / file.relative_to(self.root / "a")).read_bytes())


if __name__ == "__main__":
    unittest.main()
