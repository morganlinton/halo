import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from . import score


class Score(unittest.TestCase):
    def test_unverified_weights_stop_before_inference(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(score.subprocess, "run") as call:
            root = Path(tmp)
            (root / "adapter_model.safetensors").write_bytes(b"corrupt")
            for paired in (True, False):
                with self.assertRaises(ValueError):
                    score.score(paired, root / "out", root, 41)
            call.assert_not_called()
            self.assertFalse((root / "out").exists())

    def test_single(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(score.subprocess, "run") as call:
            output = Path(tmp) / "out"

            def run(args, *, check):
                self.assertTrue(check)
                self.assertEqual(args[-3:], ["--seed", "43", "--base"])
                output.mkdir()
                self.report(output, 8)

            call.side_effect = run
            self.assertEqual(score.score(False, output, None, 43)["score"], 8)
            with self.assertRaises(FileExistsError):
                score.score(False, output, None, 43)
            call.assert_called_once()

    def test_pairing(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(score, "selected", return_value=Path(tmp)) as selected,
            patch.object(score.subprocess, "run") as call,
        ):
            output = Path(tmp) / "out"

            def run(args, *, check):
                self.assertTrue(check)
                self.assertEqual(args[-2:], [str(output), tmp])
                for n in (41, 42, 43):
                    for label, delta in (("base", 0), ("selected", 1)):
                        folder = output / f"{label}-{n}"
                        folder.mkdir(parents=True)
                        self.report(folder, n - 40 + delta)

            call.side_effect = run
            r = score.score(True, output, None, 41)
            self.assertEqual(r["baseline"], [1, 2, 3])
            self.assertEqual(r["trained"], [2, 3, 4])
            selected.assert_called_once_with("selected")

    @staticmethod
    def report(folder, n):
        summary = {"answerable_pair_accuracy": {"total": 24, "correct": n}}
        (folder / "report.json").write_text(json.dumps({"summary": summary}))
