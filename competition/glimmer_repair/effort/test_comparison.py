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

    def test_same_score_can_hide_different_pairs(self):
        from .evidence import consistency  # noqa: PLC0415

        pairs = {"a": "one", "b": "one", "c": "two", "d": "two"}
        runs = {
            f"paired-{seed}": {"misses": [{"id": key}], "answerable_pair_accuracy": {"correct": 1}}
            for seed, key in zip((41, 42, 43), ("a", "b", "c"), strict=True)
        }
        result = consistency(pairs, runs, "paired")
        self.assertEqual(result["total_across_seeds"], 3)
        self.assertEqual(result["solved_every_seed"], [])
        self.assertEqual(result["missed_every_seed"], [])
