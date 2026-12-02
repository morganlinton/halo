import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from ..evaluate import cohort
from .data import HERE, generate, hashes


class NewSpendingTests(unittest.TestCase):
    def test_seal_partitions_and_answer_replacement(self):
        with tempfile.TemporaryDirectory() as temp:
            corpus = Path(temp) / "corpus"
            generate(corpus)
            self.assertEqual(hashes(corpus), json.loads((HERE / "fingerprints.json").read_text()))
            partitions = [cohort(corpus, name) for name in ("train", "dev", "test")]
            for field in ("pair", "question", "schema_family", "template_family"):
                sets = [{t[field] for t in split} for split in partitions]
                self.assertEqual(sum(map(len, sets)), len(set.union(*sets)))
            for arm in ("vanilla", "paired"):

                def turns(style, arm):
                    return [
                        json.loads(row)["messages"]
                        for row in (corpus / style / (arm + ".jsonl")).read_text().splitlines()
                    ]

                uniform, varied = turns("uniform", arm), turns("varied", arm)
                self.assertEqual([r[::2] for r in uniform], [r[::2] for r in varied])
                self.assertEqual({len(r) for r in varied}, {2 if arm == "vanilla" else 4})
                targets = [msg["content"] for chat in varied for msg in chat[1::2]]
                self.assertEqual(len(targets), 144)
                self.assertEqual(sum(s.startswith("WITH receipt_sums") for s in targets), 36)
                self.assertFalse(any(s.startswith("WITH period AS") for s in targets))
                if arm == "vanilla":
                    singles = Counter(targets)
                else:
                    self.assertEqual(Counter(targets), singles)
