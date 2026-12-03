import unittest

from .comparison import RUNS, contrast


class Comparison(unittest.TestCase):
    def test_direction_and_ties(self):
        left = {"a": True, "b": True, "c": False, "d": False}
        right = {"a": False, "b": True, "c": False, "d": True}
        self.assertEqual(
            contrast(left, right),
            {"difference": 0, "gained": ["d"], "lost": ["a"], "both_correct": ["b"], "both_missed": ["c"]},
        )
        with self.assertRaises(ValueError):
            contrast(left, {"a": True})
        self.assertEqual(len(set(RUNS)), 11)

    def test_training_seed_is_separate_from_inference_seed(self):
        from .reserved import settings  # noqa: PLC0415

        self.assertEqual(settings("paired-43"), ("paired-43", 41))
        self.assertEqual(settings("vanilla-41-repeat-42"), ("vanilla-41", 42))
        self.assertEqual(settings("base-repeat-43"), ("base", 43))
        with self.assertRaises(ValueError):
            settings("paired-43-repeat-42")
