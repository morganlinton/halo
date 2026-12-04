import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from .. import blind, build
from .audit import advance, breakdown, check_sql, interval
from .build import HERE, domains, prepare, reverse, rows, user
from .score import evaluate


class IndependentTests(unittest.TestCase):
    def test_rule(self):
        base = {"exact": ["a"], "decisions": ["a"], "false_complete": 2}
        win = {"exact": ["a", "b"], "decisions": ["a"], "false_complete": 1}
        self.assertTrue(advance([win, base, win], base))
        self.assertFalse(advance([win, base, base], base))
        self.assertFalse(advance([{**win, "decisions": []}] * 3, base))
        self.assertFalse(advance([{**win, "false_complete": 2}] * 3, base))
        self.assertEqual(interval([base] * 3, base), (0, 0, 0))

    def test_freeze(self):
        old = build.TRAIN + build.DEV + build.TEST + blind.DOMAINS
        self.assertEqual(len({d[0] for d in domains()}), 48)
        self.assertFalse({d[0] for d in domains()} & {d[0] for d in old})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "inputs"
            self.assertEqual(prepare(root), json.loads((HERE / "frozen.json").read_text()))
            for name, n, unique in [("hidden", 144, 72), ("reversed", 144, 144), ("probe", 384, 384)]:
                chats = [json.loads(x)["messages"] for x in (root / f"{name}.jsonl").read_text().splitlines()]
                self.assertEqual((len(chats), len(set(map(str, chats)))), (n, unique))
                self.assertNotIn("Requested:", str(chats))
                if name != "probe":
                    self.assertEqual(Counter(c[-1]["content"] for c in chats), dict.fromkeys("ABCD", 36))
                else:
                    self.assertTrue(all(c[-1]["role"] == "user" and len(c) == 10 for c in chats))

    def test_no_target_and_oracle(self):
        labels = {}
        for r in rows():
            self.assertEqual(user(r), user({**r, "target": 3 - r["target"], "ids": [], "code": 0, "roster": []}))
            self.assertEqual(reverse(reverse(r)), r)
            k = blind.key(r, False)
            self.assertEqual(labels.setdefault(k, build.answer(r, "event")), build.answer(r, "event"))
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "out"
            lines = [json.dumps({"id": k, **{a: int(a == v) for a in "ABCD"}}) for k, v in labels.items()]
            p.write_text("\n".join(lines))
            v = evaluate(p)
            check_sql(p, v)
            self.assertEqual(breakdown(p), [0, 0, 192])
            self.assertEqual(
                [len(v["exact"]), len(v["decisions"]), v["named"], v["order_disagreements"]], [48, 48, 384, 0]
            )
            self.assertEqual(v["false_complete"] + v["false_missing"], 0)
            p.write_text("\n".join(lines[:-1]))
            with self.assertRaises(ValueError):
                evaluate(p)
