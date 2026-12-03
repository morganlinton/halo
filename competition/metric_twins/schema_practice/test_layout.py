import tempfile
import unittest
from pathlib import Path

from ..evaluate import execute, reference
from .prepare import cases


class LayoutTests(unittest.TestCase):
    def test_layouts_preserve_the_same_purchase_and_contrast(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i in (0, 17, 34):
                variants = cases(root, i)
                self.assertEqual(len({pair[0]["schema"] for pair in variants}), 4)
                for side in (0, 1):
                    self.assertEqual(len({pair[side]["question"] for pair in variants}), 1)
                for item, whole in variants:
                    equal = [
                        reference(root / f, item["sql"]) == reference(root / f, whole["sql"]) for f in item["fixtures"]
                    ]
                    self.assertEqual(equal, [True, False, False, True])

    def test_worker_reports_only_error_category(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / cases(root, 0)[0][0]["fixtures"][0]
            for sql, reason in (
                ("SELECT absent_field", "missing_column"),
                ("SELECT * FROM absent_table", "missing_table"),
            ):
                self.assertEqual(execute([db], sql), [{"error": "invalid_sql", "reason": reason}])
