import json
import tempfile
import unittest
from pathlib import Path

from ..evaluate import reference
from .prepare import HERE, cases
from .score import ARMS, SEEDS, decision
from .transfer import differences
from .validation import generate, seal


class UnitTests(unittest.TestCase):
    def test_same_sale_different_arithmetic(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i in range(4):
                a, b, c, d = cases(root, i)
                self.assertEqual(a["pair"], b["pair"])
                self.assertEqual(c["pair"], d["pair"])
                self.assertNotEqual(a["pair"], c["pair"])
                for extended, unit in ((a, c), (b, d)):
                    self.assertEqual(extended["question"], unit["question"])
                    self.assertNotIn("*", extended["sql"])
                    self.assertIn("*", unit["sql"])
                    for j, (x, y) in enumerate(zip(extended["fixtures"], unit["fixtures"], strict=True)):
                        gold = reference(root / x, extended["sql"])
                        self.assertEqual(gold, reference(root / y, unit["sql"]))
                        if j == 1:
                            self.assertNotEqual(gold, reference(root / x, extended["wrong_quantity_sql"]))
                            self.assertNotEqual(gold, reference(root / y, unit["wrong_quantity_sql"]))

    def test_validation_is_frozen_and_tampering_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "quiz"
            self.assertEqual(generate(root), json.loads((HERE / "validation.json").read_text()))
            tasks = [json.loads(line) for line in (root / "validation.jsonl").read_text().splitlines()]
            self.assertEqual(len(tasks), 192)
            self.assertEqual(len({t["group"] for t in tasks}), 24)
            self.assertEqual(len({t["schema_family"] for t in tasks}), 4)
            (root / "test.jsonl").write_text("")
            with self.assertRaises(ValueError):
                seal(root)

    def test_selection_ignores_one_layout_wins(self):
        base = {
            "pairs": 7,
            "valid": 64,
            "wrong_result": 32,
            "item": 25,
            "whole": 7,
            "sku_ledger_pairs": 5,
            "quantity_book_pairs": 2,
        }
        trials = {
            seed: {
                "base": base,
                **{
                    arm: {
                        **base,
                        "pairs": 12,
                        "whole": 12,
                        "wrong_result": 27,
                        "sku_ledger_pairs": 12,
                        "quantity_book_pairs": 0,
                    }
                    for arm in ARMS
                },
            }
            for seed in SEEDS
        }
        self.assertIsNone(decision(trials)["advance_to_validation"])
        for seed in SEEDS[:2]:
            trials[seed]["units-paired"].update(sku_ledger_pairs=10, quantity_book_pairs=2)
        self.assertEqual(decision(trials)["advance_to_validation"], "units-paired")

    def test_case_resampling_keeps_four_wordings_together(self):
        result = differences([1] * 24)
        self.assertEqual(result["won"], 24)
        self.assertEqual(result["scenario_bootstrap_95"], [0.25, 0.25])
        self.assertEqual(differences([-4, 0, 4])["pair_rate_difference"], 0)
