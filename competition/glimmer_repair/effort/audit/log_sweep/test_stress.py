import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import run


class Stress(unittest.TestCase):
    def test_design(self):
        self.assertEqual(len(run.SETS), 3431)
        for i in (0, 6, 11, 3430, 3431, 4454):
            seen = {}
            for repo, m, e, k, n, ok, accepted, cost in sorted(run.history("example", i)):
                key = repo, m, e, k
                self.assertEqual(n, seen.get(key, 0) + 1)
                self.assertGreater(cost, 0)
                self.assertLessEqual(accepted, ok)
                seen[key] = 100 if ok else n
            self.assertTrue(all(v in (100, 3) for v in seen.values()))

    def test_replay(self):
        for layout in ("campaign", "attempt_meta"):
            query = run.w.sql(layout, "example", 0, 0)
            with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=1) as pool:
                rows = run.batch(
                    Path(tmp), layout, "example", [0, 6, 3431], [("a-retry-0", query), ("a-retry-0", "SELECT 0")], pool
                )
                self.assertEqual(rows[0]["counts"], {"correct": 3})
                self.assertEqual(rows[1]["first"]["index"], 0)
