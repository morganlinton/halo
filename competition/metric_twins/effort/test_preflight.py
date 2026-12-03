import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from .preflight import destination, hashes, outstanding, verify_archive


class Preflight(unittest.TestCase):
    def test_duplicate_checksum_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hashes"
            path.write_text("a  demo\nb  demo\n")
            with self.assertRaises(ValueError):
                hashes(path)

    def test_private_draft_reports_missing_fields(self):
        manifest = {
            "finetune": {"checkpoint": "team/adapter", "dataset": "", "eval_data": "", "post": ""},
            "writeup": "https://example.hf.space",
            "partner_tracks": [],
            "final_review": False,
        }
        self.assertEqual(
            outstanding(manifest),
            ["finetune.dataset", "finetune.eval_data", "finetune.post", "final_review (requires participant review)"],
        )
        self.assertFalse(destination("https://huggingface.co.example.org/a/b", {"huggingface.co"}))

    def test_incomplete_archive_fails_before_scoring(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with ZipFile(root / "fixtures.zip", "w") as archive:
                archive.writestr("prompts.jsonl", "")
            with self.assertRaisesRegex(ValueError, "archive members"):
                verify_archive(root)
