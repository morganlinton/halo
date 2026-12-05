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
