import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from ... import blind, build
from ..audit import check_sql
from ..build import domains
from .audit import passes
from .build import HERE, lines, prepare, rows, training
from .score import evaluate


class NeitherTests(unittest.TestCase):
    def test_rule_rejects_trading_one_error_for_another(self):
        base = {"exact": [], "decisions": [], "false_complete": 10, "false_missing": 2}
        win = {**base, "false_complete": 5}
        self.assertTrue(passes([win, win, base], [base] * 3))
        self.assertFalse(passes([win, base, base], [base] * 3))
        self.assertFalse(passes([{**win, "false_missing": 7}] * 3, [base] * 3))

    def test_inputs(self):
        old = build.TRAIN + build.DEV + build.TEST + blind.DOMAINS + domains()
        names = {d[0] for d in lines("quiz.txt")}
        self.assertEqual(len(names), 48)
        self.assertFalse(names & {d[0] for d in old})
        for arm, counts in [("balanced", [72] * 4), ("neither", [36, 36, 36, 180])]:
            chats = training(arm)
            self.assertEqual(len(set(map(str, chats))), 288)
            self.assertEqual(
                Counter(c["messages"][-1]["content"] for c in chats), dict(zip("ABCD", counts, strict=True))
            )
            self.assertNotIn("Requested:", str(chats))
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "data"
            self.assertEqual(prepare(p), json.loads((HERE / "frozen.json").read_text()))
            probe = (p / "probe.jsonl").read_text()
            self.assertEqual(len(probe.splitlines()), 384)
            self.assertNotIn("Requested:", probe)
            self.assertTrue(all(json.loads(s)["messages"][-1]["role"] == "user" for s in probe.splitlines()))

    def test_oracle_and_reject_all(self):
        data = list(rows())
        labels = {blind.key(r, False): build.answer(r, "event") for r in data}
        self.assertEqual(Counter(len(r["ids"]) for r in data if not r["code"]), {4: 128, 8: 64})
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "output"
            for reject in (False, True):
                p.write_text(
                    "\n".join(
                        json.dumps({"id": k, **{a: int(a == ("D" if reject else v)) for a in "ABCD"}})
                        for k, v in labels.items()
                    )
                )
                result = evaluate(p)
                check_sql(p, result, data)
                self.assertEqual(result["rejected"], 96)
                self.assertEqual(result["useful_rejected"], 288 if reject else 0)
                self.assertEqual(result["false_missing"], 96 if reject else 0)
                self.assertEqual(len(result["exact"]), 0 if reject else 48)
