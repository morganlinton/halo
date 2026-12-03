import tempfile
import unittest
from pathlib import Path

from .rehearse import check_adapter, science_score


class Rehearsal(unittest.TestCase):
    def test_wrong_weights_stop_before_inference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "adapter_model.safetensors").write_bytes(b"wrong")
            with self.assertRaises(ValueError):
                check_adapter(root)

    def test_strict_arc_scoring(self):
        answers = {"a": "A", "b": "2"}
        self.assertEqual(science_score(answers, {"a": " A\n", "b": "2 because"})["missed"], ["b"])
        with self.assertRaises(ValueError):
            science_score(answers, {"a": "A"})
