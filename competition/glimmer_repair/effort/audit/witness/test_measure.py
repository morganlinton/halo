import json
import random
import tempfile
import unittest
from pathlib import Path

from .measure import designs, draw, materialize, separates, validate
from .overlap import coverage
from .repair import replay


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

    def test_two_logs_count_shared_errors_once(self):
        logs = {
            name: {"caught_ids": ids}
            for name, ids in [
                ("designer/a", [0, 1]),
                ("designer/b", [1, 2]),
                ("random/0", [0]),
                ("random/1", [0]),
                ("random/2", [0]),
                ("search/0", [2]),
                ("search/1", [3]),
            ]
        }
        result = coverage({"designs": logs, "catalog": [{"original": "wrong"}] * 5 + [{"original": "passed"}]})
        self.assertEqual(result["caught"], 3)
        self.assertEqual(result["both"], [1])
        self.assertEqual(result["missed"], [3, 4])
        self.assertEqual(result["missed_by_every_log"], [4])
        self.assertEqual(result["random"]["mean"], 1)
        self.assertEqual(result["search"]["mean"], 2)
        self.assertEqual(result["random"]["triples"], {"count": 1, "mean": 1, "high": 1, "all_known": 0})

    def test_targeted_replay(self):
        root = Path(__file__).parent
        report = json.loads((root / "controls.json").read_text())
        report["designs"]["designer/deepseek-flash"] = json.loads((root / "blind-results.json").read_text())[
            "designer/deepseek-flash"
        ]
        self.assertEqual(replay(report), json.loads((root / "repair-results.json").read_text()))
