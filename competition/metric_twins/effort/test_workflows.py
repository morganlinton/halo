import json
import tempfile
import unittest
from pathlib import Path

from .workflows import HERE, SPLITS, generate, reference


class Workflows(unittest.TestCase):
    def test_frozen_splits_and_contrasts(self):
        seal = json.loads((HERE / "seal.json").read_text())
        seen = set()
        with tempfile.TemporaryDirectory() as tmp:
            for split in SPLITS:
                root = Path(tmp) / split
                self.assertEqual(generate(root, split), seal[split])
                tasks = list(map(json.loads, (root / f"{split}.jsonl").read_text().splitlines()))
                families = {t[k] for t in tasks for k in ("schema_family", "template_family", "group")}
                self.assertTrue(seen.isdisjoint(families))
                seen.update(families)
                for a, b in zip(tasks[::2], tasks[1::2], strict=True):
                    self.assertEqual(a["pair"], b["pair"])
                    self.assertEqual(a["fixtures"], b["fixtures"])
                    for f, match in zip(a["fixtures"][:2], (True, False), strict=True):
                        left, right = [sorted(reference(root / f, t["sql"])["rows"]) for t in (a, b)]
                        self.assertEqual(left == right, match)
