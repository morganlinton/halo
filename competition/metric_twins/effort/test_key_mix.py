import json
import tempfile
import unittest
from pathlib import Path

from .field_check import alternate
from .grade import rows
from .key_mix import HERE, build, cohorts, digest
from .key_report import combine, verify, verify_prompts
from .report import ARMS


class MatchedMix(unittest.TestCase):
    def test_frozen_prompts_and_matched_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root)
            hashes = json.loads((HERE / "key_mix.json").read_text())["sha256"]
            for name in ("prompts.jsonl", "glossary.jsonl", "mix/ids.jsonl"):
                self.assertEqual(digest(root / name), hashes[name])
            groups = cohorts(root / "dev")
            verify_prompts(groups)
            glossary = {t["id"].split("/")[1]: t["schema"] for t in groups["glossary"]}
            changed = alternate(root / "dev")
            self.assertEqual(len(changed), 32)
            for before, after in zip(
                [t for t in groups["wording"] if t["id"].startswith("alternate/")], changed, strict=True
            ):
                self.assertEqual(after, dict(before, schema=glossary[before["id"].split("/")[1]]))
            prompts = rows(root / "prompts.jsonl")
            self.assertEqual(len({p["id"] for p in prompts}), 104)
            self.assertEqual(prompts[:32], rows(root / "dev/prompts.jsonl"))
            self.assertEqual(prompts[72:], rows(root / "glossary.jsonl"))

            def turns(arm):
                return sorted(
                    tuple(m["content"] for m in r["messages"][i : i + 2])
                    for r in rows(root / f"mix/{arm}.jsonl")
                    for i in range(0, len(r["messages"]), 2)
                )

            self.assertEqual(len(turns("vanilla")), 192)
            self.assertEqual(turns("vanilla"), turns("paired"))
            self.assertFalse((root / "test").exists())

    def test_reject_incomplete_or_shuffled(self):
        tasks = [{"id": "a"}, {"id": "b"}]
        predictions = [dict(t, output="SELECT 1") for t in tasks]
        self.assertEqual(len(verify(tasks, predictions)), 2)
        for invalid in (predictions[:1], predictions[::-1], predictions * 2):
            with self.assertRaises(ValueError):
                verify(tasks, invalid)

    def test_consistency_requires_same_pairs(self):
        runs = {prefix + arm: {"robust": ["a", "b"]} for arm in ARMS[1:] for prefix in ("", "old-")}
        runs["paired-43"] = {"robust": ["b", "c"]}
        report = combine(runs)
        self.assertEqual(report["aggregate"]["paired"]["all_seeds"], ["b"])
        self.assertEqual(report["changes"]["paired-43"], {"gained": ["c"], "lost": ["a"]})
