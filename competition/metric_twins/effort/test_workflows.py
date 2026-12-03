import json
import tempfile
import unittest
from pathlib import Path

from .grade import grade, load, rows
from .wording import variants
from .workflows import HERE, SPLITS, generate, reference


class Workflows(unittest.TestCase):
    def test_frozen_splits_and_contrasts(self):
        seal = json.loads((HERE / "seal.json").read_text())
        seen = set()
        with tempfile.TemporaryDirectory() as tmp:
            for split in SPLITS:
                root = Path(tmp) / split
                self.assertEqual(generate(root, split), seal[split])
                tasks = list(map(json.loads, (root / f"{split}.jsonl").read_text().splitlines()))
                families = {t[k] for t in tasks for k in ("schema_family", "template_family", "group")}
                self.assertTrue(seen.isdisjoint(families))
                seen.update(families)
                for a, b in zip(tasks[::2], tasks[1::2], strict=True):
                    self.assertEqual(a["pair"], b["pair"])
                    self.assertEqual(a["fixtures"], b["fixtures"])
                    for f, match in zip(a["fixtures"][:2], (True, False), strict=True):
                        left, right = [sorted(reference(root / f, t["sql"])["rows"]) for t in (a, b)]
                        self.assertEqual(left == right, match)

    def test_development_grader(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "dev"
            generate(root, "dev")
            tasks = list(map(json.loads, (root / "dev.jsonl").read_text().splitlines()))
            path = root / "predictions.jsonl"

            def write(queries):
                by_id = dict(zip([t["id"] for t in tasks], queries, strict=True))
                path.write_text(
                    "".join(
                        json.dumps({"id": t["id"], "output": by_id[t["id"]]}) + "\n"
                        for t in rows(root / "prompts.jsonl")
                    )
                )

            gold = [t["sql"] for t in tasks]
            write(gold)
            self.assertEqual(grade(root, path)["summary"]["answerable_pair_accuracy"]["correct"], 16)
            write([gold[i ^ 1] for i in range(len(gold))])
            report = grade(root, path)
            self.assertEqual(report["summary"]["failures"], {"wrong_result": 32})
            self.assertTrue(
                all(
                    "mixed" in d["failed_fixtures"] and "simple" not in d["failed_fixtures"] for d in report["details"]
                )
            )
            path.write_text("")
            with self.assertRaises(ValueError):
                load(root, path)

    def test_wording_keeps_measurement_fixed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "dev"
            generate(root, "dev")
            original = {t["id"]: t for t in rows(root / "dev.jsonl")}
            changed = variants(root)
            self.assertEqual(len(changed), 40)
            self.assertEqual(len({t["id"] for t in changed}), 40)
            for t in changed:
                old = original[t["id"].split("/")[1]]
                self.assertNotEqual(t["question"], old["question"])
                for key in ("schema", "fixtures", "sql", "contract", "instruction"):
                    self.assertEqual(t[key], old[key])
