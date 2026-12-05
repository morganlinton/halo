import json
import tempfile
import unittest
from pathlib import Path

from .prospect import ARMS, fixture, prompts
from .transfer import FIXED, compare, controls, inputs, read


class Transfer(unittest.TestCase):
    def test_reference_and_frozen_logs(self):
        with tempfile.TemporaryDirectory() as tmp:
            gold = {}
            paths = []
            for i, (name, (rows, labels)) in enumerate(inputs()):
                path = Path(tmp) / str(i)
                expected = fixture(path, rows, labels)
                self.assertEqual(list(expected), [r["id"] for r in prompts()])
                if name in FIXED:
                    paths.append(path)
                    gold[name] = expected
            self.assertEqual(len(list(inputs())), 48 + 64 + 3)
            self.assertEqual(gold["empty-groups"]["billing-0"]["rows"], [[0]])
            self.assertEqual(gold["empty-groups"]["spend-1"]["rows"], [[None]])
            sql = "SELECT COUNT(DISTINCT issue_id) FROM executions WHERE chosen_engine='Cedar'"
            result = compare(paths, gold, "routing-0", sql)
            self.assertEqual(
                result["deepseek"], ("wrong", {"columns": 1, "rows": [[2]]}, {"columns": 1, "rows": [[4]]})
            )
            self.assertEqual(compare(paths, gold, "routing-0", "SELECT missing FROM executions")["repair"][0], "error")

    def test_triples_do_not_double_count(self):
        hits = {f"random/{i}": {1, 2} for i in range(32)}
        self.assertEqual(
            controls(hits, "random", 2),
            {"triples": 4960, "mean": 2, "min": 2, "max": 2, "below_fixed": 0, "tied": 4960},
        )

    def test_reject_partial_or_changed_predictions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def write(name, rows):
                (root / (name + ".jsonl")).write_text("".join(json.dumps(r) + "\n" for r in rows))

            write("prompts", prompts())
            rows = [{"id": p["id"], "output": " SELECT 1 "} for p in prompts()]
            for arm in ARMS:
                write(arm, rows)
            self.assertEqual(read(root)["routing-0", "SELECT 1"], ARMS)
            write("base", rows[:-1])
            with self.assertRaisesRegex(ValueError, "base"):
                read(root)
            write("prompts", [])
            with self.assertRaisesRegex(ValueError, "drift"):
                read(root)
