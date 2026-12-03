import json
import tempfile
import unittest
from pathlib import Path

from ..evaluate import execute, reference
from .compare import SEEDS, compare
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

    def test_incomplete_or_unmatched_training_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for seed in SEEDS:
                folder = root / f"seed-{seed}"
                folder.mkdir()
                arms = [f"{a}-{b}-{seed}" for a in ("fixed", "rotate") for b in ("paired", "vanilla")]
                scores = {
                    a: {"pairs": 1, "consistent": 0, "item": 2, "whole": 1, "valid": 64} for a in ["base", *arms]
                }
                scores[f"rotate-paired-{seed}"]["pairs"] = 2
                logs = {
                    a: {"steps": 22, "epoch": 1, "training": {"num_unmasked_output_tokens_seen": 100}} for a in arms
                }
                (folder / "comparison.json").write_text(json.dumps(scores))
                (folder / "training-counts.json").write_text(json.dumps(logs))
            self.assertEqual(compare(root)["pair_differences"]["rotate-paired minus rotate-vanilla"], [1, 1, 1])
            logs[arms[0]]["training"]["num_unmasked_output_tokens_seen"] = 99
            (folder / "training-counts.json").write_text(json.dumps(logs))
            with self.assertRaisesRegex(ValueError, "Unequal supervised"):
                compare(root)
            del logs[arms[0]]
            (folder / "training-counts.json").write_text(json.dumps(logs))
            with self.assertRaisesRegex(ValueError, "Missing"):
                compare(root)
