import tempfile
import unittest
from pathlib import Path

from ...generate import dump_rows
from ..grade import rows
from .probe import CONCENTRATED, SPREAD, build, grade, value
from .replay import decision


class Decisions(unittest.TestCase):
    def test_same_totals_opposite_coverage(self):
        for n in (0, 1):
            self.assertEqual(sum(int(s[n]) for s in SPREAD), sum(int(s[n]) for s in CONCENTRATED))
        self.assertEqual(value(SPREAD, 0), value(CONCENTRATED, 0))
        self.assertEqual((value(SPREAD, 1), value(CONCENTRATED, 1)), (1, 0.5))
        self.assertEqual((value(SPREAD, 3), value(CONCENTRATED, 3)), (0, 0.5))

    def test_rank_is_distinct_from_exact_value(self):
        gold = [["Finch", "low", 0.4], ["Finch", "high", 0.6]]
        tie = [["Finch", "low", 1], ["Finch", "high", 1]]
        self.assertEqual(decision({"columns": 3, "rows": tie}, gold), "false_tie")
        self.assertEqual(decision({"columns": 3, "rows": gold}, tie), "missed_tie")
        self.assertEqual(decision({"columns": 3, "rows": gold[:1]}, gold), "unusable")

    def test_reference_and_collapsed_flags(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "probe"
            build(root)
            tasks = rows(root / "tasks.jsonl")
            path = root / "answers.jsonl"
            dump_rows(path, [{"id": t["id"], "output": t["sql"]} for t in tasks])
            self.assertEqual(sum(grade(root, path)["both_wordings"].values()), 6)
            bad = "SELECT setting, ROUND(AVG(passed),4) FROM trials GROUP BY setting"
            dump_rows(path, [{"id": t["id"], "output": bad} for t in tasks])
            self.assertEqual(sum(grade(root, path)["both_wordings"].values()), 0)
