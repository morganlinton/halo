import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from ..spending import fingerprint
from . import stage
from .rehearse import digest


class Packaging(unittest.TestCase):
    def test_allowlist_and_atomic_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = root / "candidate"
            (root / "cards").mkdir()
            for name in ("model", "training"):
                (root / "cards" / (name + ".md")).write_text(name)
            for name in ("LICENSE", "adapter_config.json", "adapter_model.safetensors", "private.txt"):
                (root / name).write_text(name)
            for name in ("paired.jsonl", "vanilla.jsonl"):
                (root / name).write_text(name)
            (root / "inputs.sha256").write_text("".join(f"{digest(p)}  {p.name}\n" for p in root.glob("*.jsonl")))
            with (
                patch.object(stage, "HERE", root),
                patch.object(stage, "LICENSE_SHA", digest(root / "LICENSE")),
                patch.object(stage, "check_adapter") as check,
            ):
                (root / "paired.jsonl").write_text("changed")
                with self.assertRaisesRegex(ValueError, "Training bytes"):
                    stage.stage(root, root, output)
                self.assertFalse(output.exists())
                (root / "paired.jsonl").write_text("paired.jsonl")
                stage.stage(root, root, output)
                self.assertTrue(check.called)
                self.assertFalse(list(output.rglob("private.txt")))
                for line in (output / "SHA256SUMS").read_text().splitlines():
                    expected, name = line.split()
                    self.assertEqual(digest(output / name), expected)
                with self.assertRaises(FileExistsError):
                    stage.stage(root, root, output)

    def test_evaluation_archive_preserves_the_frozen_split(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "model").mkdir()
            (root / "model/LICENSE").write_text("test")
            stage.evaluation(root)
            data = root / "evaluation"
            unpacked = root / "unpacked"
            with ZipFile(data / "fixtures.zip") as archive:
                archive.extractall(unpacked)
            self.assertEqual(digest(data / "prompts.jsonl"), digest(unpacked / "prompts.jsonl"))
            expected = json.loads((stage.HERE / "seal.json").read_text())["test"]
            self.assertEqual(fingerprint(unpacked, "test"), expected)
