import random
import tempfile
import unittest
from pathlib import Path

from .measure import designs, draw, materialize, separates, validate


class Witness(unittest.TestCase):
    def test_untrusted_values(self):
        for column, value in [(0, "Cedar'; DROP TABLE calls"), (2, "medium"), (3, True), (4, 2), (5, 0), (5, 61)]:
            data = draw(random.Random(1))
            data[0][column] = value
            with self.assertRaises(ValueError):
                validate(data)

    def test_control_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            generated = dict(designs(root))
            self.assertEqual(len(generated), 64)
            self.assertEqual(generated, dict(designs(root)))
            for i in range(32):
                self.assertGreaterEqual(separates(generated[f"search/{i}"]), separates(generated[f"random/{i}"]))
            gold = materialize(root / "db", generated["random/0"])
            self.assertEqual(gold["labels-0"]["rows"], [[1]])
            self.assertEqual(gold["labels-1"]["rows"], [[3]])
