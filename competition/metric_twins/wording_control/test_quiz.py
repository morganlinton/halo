"""Ensure rephrasing changes only the question and the grader catches one changed answer."""

import json
import tempfile
import unittest
from itertools import groupby
from pathlib import Path

from ..generate import dump_rows
from .quiz import PRODUCTS, SEAL, generate, seal, summarize


class WordingTests(unittest.TestCase):
    def test_matched_inputs_and_wording_sensitive_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "quiz"
            generate(root)
            self.assertEqual(seal(root), json.loads(SEAL.read_text()))
            tasks = [json.loads(line) for line in (root / "test.jsonl").read_text().splitlines()]
            self.assertEqual(len(tasks), 64)
            self.assertEqual(len({tuple(t["fixtures"]) for t in tasks}), 1)
            self.assertEqual(len({t["schema"] for t in tasks}), 1)
            for _, rows in groupby(tasks, key=lambda t: t["group"]):
                group = list(rows)
                for metric in ("item", "whole"):
                    variants = [t for t in group if t["contract"]["metric"] == metric]
                    self.assertEqual(len({t["question"] for t in variants}), 4)
                    self.assertEqual(len({t["sql"] for t in variants}), 1)
                    self.assertTrue(all(t["contract"] == variants[0]["contract"] for t in variants))

            answers = {t["id"]: t["sql"] for t in tasks}
            # Give exactly one whole-purchase prompt its item-only twin's SQL.
            answers[tasks[1]["id"]] = tasks[0]["sql"]
            prompts = [json.loads(line) for line in (root / "prompts.jsonl").read_text().splitlines()]
            path = root / "predictions.jsonl"
            dump_rows(path, [{"id": p["id"], "output": answers[p["id"]]} for p in prompts])
            report = summarize(root, path)
            self.assertEqual(report["robustness"]["both_all_four"], len(PRODUCTS) - 1)
            self.assertEqual(report["robustness"]["whole_mixed"], 1)
            self.assertEqual(report["summary"]["answerable_pair_accuracy"]["correct"], 31)
