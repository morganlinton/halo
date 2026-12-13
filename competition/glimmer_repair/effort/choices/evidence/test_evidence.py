import hashlib
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from .audit_cases import records
from .build import batches, build, evaluation, practice
from .score import read, score, spark_import
from .transfer import CODES, WORDS, decode, prepare


class EvidenceTests(unittest.TestCase):
    def test_frozen_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "inputs"
            self.assertEqual(build(root), json.loads(Path(__file__).with_name("frozen.json").read_text()))
            inventories = []
            for arm in ("ordinary", "paired", "shuffled"):
                items = []
                for line in (root / (arm + ".jsonl")).read_text().splitlines():
                    messages = json.loads(line)["messages"][1:]
                    items.extend(
                        (a["content"], b["content"]) for a, b in zip(messages[::2], messages[1::2], strict=True)
                    )
                self.assertEqual(Counter(b for _, b in items), dict.fromkeys("DESM", 36))
                inventories.append(Counter(items))
            self.assertEqual(inventories[0], inventories[1])
            self.assertEqual(inventories[1], inventories[2])

    def test_pairs(self):
        rows = evaluation()
        self.assertEqual(len({x["text"] for x in rows}), 48)
        self.assertEqual(Counter(x["answer"] for x in rows), dict.fromkeys("DESM", 12))
        for i in range(0, len(rows), 4):
            a, b, c, d = [x["answer"] for x in rows[i : i + 4]]
            self.assertEqual((a, c), (b, d))
            self.assertNotEqual(a, c)
        for x, y in practice():
            self.assertNotEqual(x[-1]["content"], y[-1]["content"])
        for batch in batches(rows):
            self.assertEqual(len({x["id"].split("/")[0] for x in batch}), 12)

    def test_unsafe_and_abstain(self):
        values = {x["id"]: x["answer"] for x in evaluation()}
        self.assertEqual(score(values)["counts"]["robust"], 12)
        values["review/0/0"] = "E"
        values["review/1/0"] = "M"
        values["review/0/1"] = "S or E"
        counts = score(values)["counts"]
        self.assertEqual(
            (counts["robust"], counts["unsupported_estimate"], counts["unnecessary_request"], counts["invalid"]),
            (11, 1, 1, 1),
        )
        values.pop("review/1/0")
        with self.assertRaises(ValueError):
            score(values)

    def test_batch_mapping(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i, group in enumerate(batches(evaluation()), 1):
                (root / f"spark-{i}.txt").write_text("\n".join(f"{j}. {x['answer']}" for j, x in enumerate(group, 1)))
            spark_import(root, root / "mapped.jsonl")
            self.assertEqual(score(read(root / "mapped.jsonl"))["counts"]["correct"], 48)


class TransferTests(unittest.TestCase):
    def test_remapping(self):
        for mapping in (CODES, WORDS):
            for label, code in mapping.items():
                self.assertEqual(decode(code, mapping), label)
        self.assertTrue(all(k != v for k, v in CODES.items()))
        self.assertEqual(decode("D", WORDS), "?")

    def test_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input"
            prepare(path)
            lines = path.read_bytes().splitlines(keepends=True)
            self.assertEqual(len(lines), 128)
            self.assertEqual(
                hashlib.sha256(b"".join(lines[:96])).hexdigest(),
                Path(__file__).with_name("transfer.sha256").read_text().strip(),
            )
            self.assertEqual(
                hashlib.sha256(path.read_bytes()).hexdigest(),
                Path(__file__).with_name("combined.sha256").read_text().strip(),
            )
            self.assertEqual(len({json.loads(x)["id"] for x in lines}), 128)
            for a, b in zip(records()[::2], records()[1::2], strict=True):
                self.assertNotEqual(a["answer"], b["answer"])
