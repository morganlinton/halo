import json
import tempfile
import unittest
from pathlib import Path

from . import blind
from .audit import beats, check_sql
from .build import DEV, TEST, TRAIN, answer, prepare, records
from .score import evaluate, threshold


class EventTests(unittest.TestCase):
    def test_advance_requires_two_wins_and_fewer_false_claims(self):
        def row(n, errors):
            return {"exact": list(range(n)), "false_complete": errors}

        control = [row(1, 1)] * 3
        self.assertTrue(beats([row(2, 0)] * 3, control))
        self.assertFalse(beats([row(2, 1)] * 3, control))
        self.assertFalse(beats([row(4, 0), row(1, 0), row(0, 0)], control))

    def test_hidden(self):
        self.assertFalse({d[0] for d in blind.DOMAINS} & {d[0] for d in TRAIN + DEV + TEST})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "probe"
            self.assertEqual(blind.prepare(path), Path(__file__).with_name("blind.sha256").read_text().strip())
            items = [json.loads(s) for s in path.read_text().splitlines()]
            self.assertEqual(len(items), 192)
            for item in items:
                self.assertEqual("Requested:" in str(item["messages"]), "/shared/" not in item["id"])
            labels = {blind.key(r, b): answer(r, "event") for r in blind.rows() for b in (True, False)}
            path.write_text(
                "\n".join(json.dumps({"id": k, **{x: int(x == v) for x in "ABCD"}}) for k, v in labels.items())
            )
            for v in blind.evaluate(path).values():
                self.assertEqual((len(v["exact"]), v["false_complete"], v["named"]), (8, 0, 128))

    def test_freeze(self):
        self.assertEqual(len({x[0] for x in TRAIN + DEV + TEST}), 34)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "data"
            self.assertEqual(prepare(p), json.loads(Path(__file__).with_name("frozen.json").read_text()))
            direct, event = [
                [json.loads(s)["messages"] for s in (p / f"{a}.jsonl").read_text().splitlines()]
                for a in ("direct", "event")
            ]
            self.assertEqual(len(direct), 144)
            self.assertEqual([x[1] for x in direct], [x[1] for x in event])
            self.assertEqual([sum(x[-1]["content"] == k for x in event) for k in "ABCD"], [36] * 4)
            self.assertEqual(len((p / "probe.jsonl").read_text().splitlines()), 512)

    def test_rosters(self):
        rows = list(records("test"))
        for i in range(0, len(rows), 4):
            group = rows[i : i + 4]
            _, domain, view, side, _ = group[0]["id"].split("/")
            covered = set().union(*(set(r["ids"]) for r in group if answer(r, "direct") == "Y"))
            missing = int(domain) % 4 in ({1, 3} if side == "1" else {0, 3})
            self.assertEqual(set(group[0]["roster"]) - covered, {group[0]["roster"][-1]} if missing else set())
            if view == "1":
                self.assertEqual(
                    [answer(r, "direct") for r in group], [answer(r, "direct") for r in rows[i - 8 : i - 4]]
                )

    def test_oracle_and_dev_only(self):
        pred = {}
        for split in ("dev", "test"):
            for r in records(split):
                for arm in ("direct", "event"):
                    pred[arm + "/" + r["id"]] = {k: int(k == answer(r, arm)) for k in "NYABCD"}
        for mode in ("direct", "event", "calibrated"):
            v = evaluate(pred, mode)
            check_sql(pred, mode, v)
            self.assertEqual((len(v["exact"]), len(v["decisions"]), v["false_complete"]), (12, 12, 0))
        before = threshold(pred)
        for key, v in pred.items():
            if "/test/" in key:
                v.update(Y=5, N=0)
        self.assertEqual(threshold(pred), before)
        # Four incomplete reports lack the final ID even if every field is accepted.
        self.assertEqual(evaluate(pred, "direct")["false_complete"], 20)
