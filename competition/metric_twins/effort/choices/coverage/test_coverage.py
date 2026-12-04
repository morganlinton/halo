import json
import tempfile
import unittest
from collections import Counter, defaultdict
from pathlib import Path

from . import consistency, controls, ledger, switch
from .build import ARMS, TEST, TRAIN, build, corpus, target, truth
from .score import interpret, reconcile, score


class CoverageTests(unittest.TestCase):
    def test_consistency_requires_same_pairs(self):
        runs = {
            f"sources-{seed}": {"pairs": {"decision": {"passed": ["shared", str(seed)]}}}
            for seed in (41, 42, 43)
        }
        self.assertEqual(consistency.passed(runs, "sources", "decision"), {"shared"})
        del runs["sources-43"]
        with self.assertRaises(KeyError):
            consistency.passed(runs, "sources", "decision")

    def test_format_ceiling_keeps_valid_errors(self):
        rows = ledger.records()
        predictions = {r["id"]: "invalid" for r in rows}
        self.assertEqual(consistency.ceiling(rows, predictions), 1)
        predictions["0/0/0"] = "NONE"
        self.assertEqual(consistency.ceiling(rows, predictions), 0)

    def test_pairs(self):
        for split in (False, True):
            groups = defaultdict(list)
            for x in corpus(split):
                if not x["wording"]:
                    groups[x["id"].split("/")[0]].append(x)
                domain = next(t for t in (TEST if split else TRAIN) if t[0] == x["noun"])
                eligible = {k for k, v in x["feeds"].items() if v["field"] in domain[2:4]}
                missing = set(x["roster"])
                for k in eligible:
                    missing.difference_update(x["feeds"][k]["ids"])
                self.assertEqual(truth(x), (eligible, missing))
            for a, b in groups.values():
                self.assertEqual(a["roster"], b["roster"])
                self.assertEqual(
                    [len(v["ids"]) for v in a["feeds"].values()], [len(v["ids"]) for v in b["feeds"].values()]
                )
                self.assertEqual(bool(truth(a)[1]) != bool(truth(b)[1]), a["kind"] in ("meaning", "identity"))
                if a["kind"] == "identity":

                    def hist(x):
                        return Counter(i for v in x["feeds"].values() for i in v["ids"])

                    self.assertEqual(hist(a), hist(b))

    def test_duplicates(self):
        feeds = {"A": [1, 1, 2], "B": [2, 3], "C": [3, 4]}
        self.assertEqual(reconcile([1, 2, 3, 4], feeds, ["A", "B"]), {4})
        self.assertEqual(reconcile([1, 2, 3, 4], feeds, ["A", "B", "C"]), set())
        for bad in ("", "D", "A A", "A plus C"):
            self.assertIsNone(interpret("sources", bad, [1, 2, 3, 4], feeds)[0])
        self.assertIsNone(interpret("witness", "4 COMPLETE", [1, 2, 3, 4], feeds)[0])

    def test_scores(self):
        rows = corpus(True)
        for arm in ARMS:
            oracle = {x["id"]: target(x, arm) for x in rows}
            self.assertEqual(score(arm, oracle)["pairs"]["decision"]["count"], 36)
            oracle.pop(rows[0]["id"])
            with self.assertRaises(ValueError):
                score(arm, oracle)
        constant = score("direct", {x["id"]: "COMPLETE" for x in rows})
        self.assertEqual(constant["questions"]["false_complete"], 72)
        self.assertEqual(constant["pairs"]["decision"]["count"], 6)

    def test_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "inputs"
            self.assertEqual(build(root), json.loads(Path(__file__).with_name("frozen.json").read_text()))
            bags = []
            for arm in ("sources", "paired", "shuffled"):
                bag = Counter()
                for line in (root / (arm + ".jsonl")).read_text().splitlines():
                    turns = json.loads(line)["messages"][1:]
                    bag.update((a["content"], b["content"]) for a, b in zip(turns[::2], turns[1::2], strict=True))
                bags.append(bag)
            self.assertEqual(bags[0], bags[1])
            self.assertEqual(bags[1], bags[2])


class SwitchTests(unittest.TestCase):
    def test_switch(self):
        rows = switch.records()
        for i in range(0, len(rows), 4):
            a, b, c, d = rows[i : i + 4]

            def visible(x):
                return {k: (v["field"], v["ids"]) for k, v in x["feeds"].items()}

            self.assertEqual(visible(a), visible(c))
            self.assertEqual(visible(b), visible(d))
            self.assertEqual(truth(a)[1], truth(b)[1])
            self.assertEqual(truth(c)[1], truth(d)[1])
        for arm in ARMS:
            oracle = {r["id"]: target(r, arm) for r in rows}
            self.assertEqual(score(arm, oracle, rows)["pairs"]["decision"]["count"], 16)
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(
                switch.build(Path(tmp) / "data"), json.loads(Path(__file__).with_name("switch.json").read_text())
            )


class ReplayTests(unittest.TestCase):
    def test_ledger(self):
        self.assertEqual(
            [truth(x)[1] for x in ledger.records()], [set(), set(), set(range(76, 81)), set(range(76, 81))]
        )

    def test_pack_unpack(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(
                controls.prepare(root / "inputs"), json.loads(Path(__file__).with_name("combined.json").read_text())
            )
            folder = root / "outputs"
            folder.mkdir()
            rows = [json.loads(x) for x in (root / "inputs/direct-probe.jsonl").read_text().splitlines()]
            self.assertEqual(len(rows), 280)
            (folder / "model.jsonl").write_text(
                "".join(json.dumps({"id": x["id"], "output": "MISSING"}) + "\n" for x in rows)
            )
            controls.unpack(folder, root / "split")
            for name, n in [
                ("switch", 64),
                ("examples", 144),
                ("switch-examples", 64),
                ("ledger", 4),
                ("ledger-examples", 4),
            ]:
                self.assertEqual(len((root / "split" / name / "model.jsonl").read_text().splitlines()), n)
