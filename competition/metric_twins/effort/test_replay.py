import json
import tempfile
import unittest
from pathlib import Path

from .replay import build
from .show import example
from .workflows import HERE, generate


class Explorer(unittest.TestCase):
    def test_easy_log_can_hide_a_recorded_miss(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "dev"
            generate(root, "dev")
            page = Path(tmp) / "demo.html"
            build(root, [HERE / "results/original/base.jsonl"], page)
            embedded = page.read_text().split("const data=", 1)[1]
            pairs, _ = json.JSONDecoder().raw_decode(embedded)
            easy = full = 0
            for pair in pairs.values():
                results = [q["models"]["base"]["results"] for q in pair.values()]
                easy += all(r["simple"]["correct"] for r in results)
                full += all(log["correct"] for r in results for log in r.values())
            self.assertEqual(full, 4)
            self.assertGreater(easy, full)

    def test_walkthrough_counts_attempts_and_tickets_separately(self):
        histories = [[0, 0, 1], [1], [1], [1], [0, 0, 0], [0, 0, 0], [0, 0, 0]]
        rows = [
            ["Finch", "high", issue, attempt, passed]
            for issue, history in enumerate(histories)
            for attempt, passed in enumerate(history, 1)
        ]
        self.assertEqual(list(example(rows).values()), histories)
        with self.assertRaises(ValueError):
            example(rows[:-1])
