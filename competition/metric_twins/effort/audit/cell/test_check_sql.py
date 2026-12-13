import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from .check_sql import audit


class Check(unittest.TestCase):
    def test_replay_wrong_and_equivalent(self):
        sql = "SELECT COUNT(DISTINCT issue_id) FROM events WHERE passed=1 AND approved=1"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "case.sqlite"
            report = audit(sql, "together/1", save=path)
            self.assertEqual(report["status"], "mismatch")
            self.assertEqual(len(report["rows"]), 2)
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute(sql).fetchone(), (0,))
                self.assertEqual(db.execute(report["reference_sql"]).fetchone(), (1,))
            with self.assertRaises(FileExistsError):
                audit(sql, "together/1", save=path)
        correct = "SELECT COUNT(*) FROM (SELECT issue_id FROM events WHERE approved INTERSECT SELECT issue_id FROM events WHERE passed)"
        self.assertEqual(audit(correct, "together/1")["fixtures"], 97)

    def test_errors(self):
        self.assertEqual(audit("DELETE FROM events", "unit/0")["status"], "error")
        with self.assertRaises(ValueError):
            audit("SELECT 0", "unit/0", ["bad;sql", "g", "i", "a", "b"])
