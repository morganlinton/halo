import tempfile
import unittest
from pathlib import Path

from ....evaluate import execute
from ..cell.field import grade
from . import design, fixtures


class Retry(unittest.TestCase):
    def test_cost_and_rescue(self):
        v = fixtures.values([[(1, 100), (0, 300)]])
        self.assertEqual(v[:8], [0.5, 1, 400, 250, 50, 150, 0.5, 0])
        self.assertEqual(v[-2:], [0, 150])

    def test_pair_separation_and_executor(self):
        with tempfile.TemporaryDirectory() as tmp:
            for i, layout in enumerate(design.TEST):
                suite = fixtures.suite(Path(tmp), layout, i, fixtures.synthetic(48293 + i))
                self.assertEqual(len(suite), 19)
                for j in range(0, 16, 2):
                    self.assertEqual({g[j] == g[j + 1] for _, g in suite}, {True, False})
                for arm in ("nested", "staged"):
                    sql = design.query(layout, design.QUESTIONS[9][1], arm)
                    result = execute([suite[0][0]], sql)[0]
                    self.assertEqual(grade(result, suite[0][1][9])[0], "correct")

    def test_lessons(self):
        with tempfile.TemporaryDirectory() as tmp:
            for i, layout in enumerate(design.TRAIN):
                fixtures.suite(Path(tmp), layout, i, fixtures.synthetic(i), False)


class Decision(unittest.TestCase):
    def test_tie_missing_and_regret(self):
        from .score import decision, decisions  # noqa: PLC0415

        self.assertIs(decision(0.5, 125000), False)
        self.assertIsNone(decision(1.1, 0))
        self.assertIsNone(decision(0.1, None))
        self.assertIsNone(decision(0.1, -1))
        result = decisions(
            [{"truth": [0.5, 10000], "prediction": [0, 0]}, {"truth": [0, 1], "prediction": [None, None]}]
        )
        self.assertEqual((result["usable"], result["wrong"], result["mean_regret"]), (1, 1, 115000))

    def test_dashboard(self):
        from .check import verify  # noqa: PLC0415

        layout = design.TEST[2]
        gain, cost = [design.query(layout, design.QUESTIONS[i][1], "nested") for i in (6, 4)]
        self.assertTrue(verify(layout, gain, cost)["passed"])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.sqlite"
            result = verify(layout, gain, gain, path)
            self.assertFalse(result["passed"])
            self.assertTrue(path.exists())
            with self.assertRaises(FileExistsError):
                verify(layout, gain, gain, path)
