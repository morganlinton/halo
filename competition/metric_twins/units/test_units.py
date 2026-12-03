import tempfile
import unittest
from pathlib import Path

from ..evaluate import reference
from .prepare import cases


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
