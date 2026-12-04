import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from ..build import truth
from ..verify import sql_check
from .build import TEST, TRAIN, cases, prepare
from .cli import arguments
from .score import evaluate


class EligibilityTests(unittest.TestCase):
    def test_launch_arguments(self):
        self.assertIsNone(arguments(["probe", "output"]).adapter)
        self.assertEqual(arguments(["probe", "output", "--adapter", "/tmp/checkpoint-8"]).adapter, "/tmp/checkpoint-8")

    def test_inputs(self):
        self.assertFalse({d[0] for d in TRAIN} & {d[0] for d in TEST})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            self.assertEqual(prepare(root), json.loads(Path(__file__).with_name("frozen.json").read_text()))
            inventories = []
            for arm in ("ordinary", "matched", "shuffled"):
                counts = Counter()
                for line in (root / f"{arm}.jsonl").read_text().splitlines():
                    turns = json.loads(line)["messages"][1:]
                    counts.update((a["content"], b["content"]) for a, b in zip(turns[::2], turns[1::2], strict=True))
                self.assertEqual(len(counts), 144)
                inventories.append(counts)
            self.assertEqual(inventories[0], inventories[1])
            self.assertEqual(inventories[0], inventories[2])
            prompts = [json.loads(x) for x in (root / "probe.jsonl").read_text().splitlines()]
            self.assertEqual({p["id"] for p in prompts}, {r["id"] + "/" + k for r in cases() for k in r["feeds"]})
            self.assertTrue(all(len(p["messages"]) == 10 and p["messages"][-1]["role"] == "user" for p in prompts))

    def test_cases(self):
        rows = list(cases())
        sql_check(rows)
        for i in range(0, len(rows), 4):
            a, b, c, d = rows[i : i + 4]
            self.assertEqual(truth(a)[1], truth(b)[1])
            self.assertEqual(truth(c)[1], truth(d)[1])
            self.assertNotEqual(truth(a)[0], truth(c)[0])
            self.assertEqual(bool(truth(a)[1]) != bool(truth(c)[1]), i // 4 % 4 < 2)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "pred"
            lines = [
                json.dumps({"id": r["id"] + "/" + k, "yes": int(v["valid"]), "no": 0.5})
                for r in rows
                for k, v in r["feeds"].items()
            ]
            p.write_text("\n".join(lines))
            self.assertEqual(evaluate(p)["pairs"]["exact_sources"]["count"], 32)
            p.write_text("\n".join(lines + [lines[0]]))
            with self.assertRaises(ValueError):
                evaluate(p)
