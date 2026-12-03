import json
import tempfile
import unittest
from pathlib import Path

from .grade import rows
from .key_mix import HERE, build, digest


class MatchedMix(unittest.TestCase):
    def test_frozen_prompts_and_matched_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root)
            hashes = json.loads((HERE / "key_mix.json").read_text())["sha256"]
            for name in ("prompts.jsonl", "glossary.jsonl", "mix/ids.jsonl"):
                self.assertEqual(digest(root / name), hashes[name])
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
