import json
import random
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from ..evaluate import reference
from ..generate import export_training
from .prepare import examples


class ColumnTests(unittest.TestCase):
    def test_same_receipts_support_both_prices_and_both_scopes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i in (0, 13, 26, 39):
                rows = list(examples(root, i))
                self.assertEqual(len({t["id"] for t in rows}), 8)
                self.assertEqual(len({t["schema_family"] for t in rows}), 2)
                for offset in (0, 4):
                    group = rows[offset : offset + 4]
                    self.assertEqual(len({tuple(t["fixtures"]) for t in group}), 1)
                    self.assertEqual(len({t["question"] for t in group}), 4)
                    for side in (0, 1):
                        paid, listed = group[side], group[side + 2]
                        self.assertEqual(paid["wrong_price_sql"], listed["sql"])
                        self.assertEqual(listed["wrong_price_sql"], paid["sql"])
                        for j, path in enumerate(paid["fixtures"]):
                            a, b = [reference(root / path, t["sql"])["rows"][0][0] for t in (paid, listed)]
                            self.assertEqual(a == b, j in (0, 3))
                            self.assertLessEqual(a, b)

    def test_split_columns_require_different_amount_expressions(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = list(examples(Path(tmp), 0))
            self.assertIn("a.paid_line_cents AS cents", rows[0]["sql"])
            self.assertIn("a.units_sold*b.paid_each_cents AS cents", rows[4]["sql"])
            self.assertIn("b.line_id=a.line_id", rows[4]["sql"])

    def test_same_questions_and_answers_in_both_arms(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = list(examples(root, 7))
            export_training(root, rows, random.Random(362))

            def dialogs(arm):
                return [json.loads(line)["messages"] for line in (root / f"{arm}.jsonl").read_text().splitlines()]

            singles = dialogs("vanilla")
            pairs = dialogs("paired")
            self.assertEqual(len(singles), 8)
            self.assertEqual(len(pairs), 4)
            self.assertEqual(
                Counter(map(json.dumps, singles)),
                Counter(json.dumps(pair[i : i + 2]) for pair in pairs for i in (0, 2)),
            )
