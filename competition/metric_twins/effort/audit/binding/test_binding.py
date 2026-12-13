import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from ..cell.field import grade
from ..contracts import design as prior
from ..contracts import fixtures
from . import data, design


class Binding(unittest.TestCase):
    def test_distractors(self):
        with tempfile.TemporaryDirectory() as tmp:
            for which in (0, 1):
                suites = [design.suite(Path(tmp), which, i) for i in range(4)]
                for other in suites[1:]:
                    stride = len(other) // 20
                    self.assertEqual([g for _, g in suites[0]], [g for _, g in other[::stride]])
                for i in range(0, 16, 2):
                    self.assertEqual({g[i] == g[i + 1] for _, g in suites[0]}, {True, False})
                with closing(sqlite3.connect(suites[2][0][0])) as db:
                    self.assertEqual(
                        db.execute("SELECT c17,c04 FROM snap").fetchall(),
                        db.execute("SELECT w,n FROM snap").fetchall(),
                    )
                with closing(sqlite3.connect(suites[2][1][0])) as db:
                    self.assertNotEqual(
                        db.execute("SELECT c17,c04 FROM snap").fetchall(),
                        db.execute("SELECT w,n FROM snap").fetchall(),
                    )

    def test_all_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data.build(root / "build", [])
            original = data.read(root / "build/prior/direct.jsonl")
            maps = []
            for arm in data.ARMS:
                rows = data.read(root / "build" / (arm + ".jsonl"))
                self.assertEqual([r["messages"][:-1] for r in rows], [r["messages"][:-1] for r in original])
                maps.append(
                    {
                        r["messages"][-1]["content"]: s["messages"][-1]["content"]
                        for r, s in zip(original, rows, strict=True)
                    }
                )
            for i, layout in enumerate(prior.TRAIN):
                for path, truth in fixtures.suite(root, layout, i, False):
                    with closing(sqlite3.connect(path)) as db:
                        for j, rules in enumerate(prior.TRAIN_RULES):
                            for side, rule in enumerate(rules):
                                for mapping in maps:
                                    sql = mapping[prior.query(layout, rule, "direct")]
                                    result = {"columns": 2, "rows": db.execute(sql).fetchall()}
                                    self.assertEqual(grade(result, truth[2 * j + side]), ("correct", "same_rank"))

    def test_silent_switch(self):
        from .score import evaluate  # noqa: PLC0415

        with tempfile.TemporaryDirectory() as tmp:
            suites = {(0, 2): design.suite(Path(tmp), 0, 2)}
            key = "bind/0/2/0/0"
            wrong = evaluate(suites, (key, "SELECT unit,1.0*SUM(w)/SUM(n) FROM snap GROUP BY unit"))
            self.assertEqual(wrong["counts"]["initial_correct"], 20)
            self.assertGreater(wrong["counts"]["silent_switch"], 0)
            self.assertFalse(wrong["passed"])
            right = evaluate(suites, (key, design.reference(0, 2, 0)))
            self.assertTrue(right["passed"])
            broken = evaluate(suites, (key, "SELECT missing FROM snap"))
            self.assertEqual(broken["counts"], {"execution_failure": 40})
