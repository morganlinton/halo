"""Check that wording treatments and evaluation splits have the planned exposures."""

import json
import tempfile
import unittest
from pathlib import Path

from .design import FORMS, SPLITS, TRAIN
from .prepare import HERE, probe


class StudyTests(unittest.TestCase):
    def test_frozen_probes_and_disjoint_families(self):
        with tempfile.TemporaryDirectory() as tmp:
            form_sets = [set(TRAIN), set(FORMS["dev"]), set(FORMS["test"])]
            self.assertEqual(len(set.union(*form_sets)), 12)
            seal = json.loads((HERE / "seal.json").read_text())
            layouts = []
            for split in ("dev", "test"):
                root = Path(tmp) / split
                self.assertEqual(probe(root, split), seal[split])
                tasks = [json.loads(line) for line in (root / "test.jsonl").read_text().splitlines()]
                self.assertEqual(len(tasks), 8 * SPLITS[split][0])
                layouts.append({t["schema_family"] for t in tasks})
                for i in range(0, len(tasks), 8):
                    for side in (0, 1):
                        variants = tasks[i + side : i + 8 : 2]
                        self.assertEqual(len({t["question"] for t in variants}), 4)
                        self.assertEqual(len({t["sql"] for t in variants}), 1)
                        self.assertTrue(all(t["fixtures"] == variants[0]["fixtures"] for t in variants))
            self.assertTrue(layouts[0].isdisjoint(layouts[1]))
