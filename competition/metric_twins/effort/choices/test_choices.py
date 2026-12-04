"""Recompute answers from displayed evidence, independently of the generator's hidden state."""

import json
import re
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from .build import build, generate
from .score import grade, parse


def numbers(text):
    return [int(v) for v in re.findall(r"\d+", text)]


def recompute(row):
    lines = row["body"].splitlines()
    if lines[-2].startswith("{"):
        evidence = json.loads(lines[-2])
        note = evidence["protocol"]
        records = [evidence["records"][k] for k in "AB"]
    else:
        note, *records = lines[-4:-1]
    second = row["id"].endswith("-1")
    family = row["family"]
    values = []
    for record in records:
        if family == "budget":
            n, m, limit = numbers(note)
            c, p, d, q = numbers(record)
            jobs = [(c, p)] * n + [(d, q)] * m
            value = Decimal(sum(prob for _, prob in jobs)) / 100
            if second and sum(cost for cost, _ in jobs) > limit:
                value = Decimal(-1)
        elif family == "mix":
            a, n, b, m = numbers(record)
            groups = [[100] * a + [0] * (n - a), [100] * b + [0] * (m - b)]
            if second:
                groups = [groups[0] * m, groups[1] * n]
            value = Decimal(sum(map(sum, groups))) / sum(map(len, groups))
        elif family == "cause":
            if second and "unrecorded" in note:
                return ("DESIGN",)
            a, n = numbers(record)
            value = Decimal(100 * a) / n
        elif "unavailable" in record:
            n = numbers(note)[0]
            a, b = numbers(record)
            if max(0, a + b - n) >= min(a, b):
                raise ValueError("Overlap determined")
            if second:
                return ("LINK",)
            value = Decimal(100 * (a + b)) / (2 * n)
        else:
            outcomes = [tuple(map(int, s)) for s in re.findall(r"[01]{2}", record)]
            if second:
                flags = list(map(all, outcomes))
            elif family == "retry":
                flags = list(map(any, outcomes))
            else:
                flags = [bit for item in outcomes for bit in item]
            value = Decimal(100 * sum(flags)) / len(flags)
        values.append(value)
    a, b = values
    return ("T" if abs(a - b) < Decimal("1e-20") else "A" if a > b else "B", round(a, 2), round(b, 2))


class ChoiceTests(unittest.TestCase):
    def test_all_visible_evidence(self):
        seen = set()
        for arm, data in generate():
            self.assertEqual(len(data), {"ordinary": 180, "contrast": 180, "dev": 60, "sealed": 100}[arm])
            for row in data:
                self.assertNotIn(row["body"], seen)
                seen.add(row["body"])
                self.assertEqual(recompute(row), parse(row["answer"]), row["id"])

    def test_freeze(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "inputs"
            self.assertEqual(build(root), json.loads(Path(__file__).with_name("frozen.json").read_text()))
            self.assertEqual({f.stem for f in root.iterdir()}, {"ordinary", "contrast", "plain", "strong", "gold"})
            for arm in ("plain", "strong"):
                for line in (root / (arm + ".jsonl")).read_text().splitlines():
                    self.assertEqual([x["role"] for x in json.loads(line)["messages"]], ["system", "user"])

    def test_metrics(self):
        data = dict(generate())["dev"]
        outputs = [{"id": x["id"], "output": x["answer"]} for x in data]
        report = grade(data, outputs)["all"]
        self.assertEqual((report["both_exact"], report["reversal_choices"]), (30, 9))
        with self.assertRaises(ValueError):
            grade(data, outputs + outputs[:1])
        for x in outputs:
            if x["output"] == "LINK":
                x["output"] = "A 100 50"
        report = grade(data, outputs)["all"]
        self.assertEqual((report["both_exact"], report["unsupported_numeric"]), (27, 3))

    def test_format(self):
        self.assertFalse(parse("A NaN 1"))
        self.assertFalse(parse("B 1 2 extra"))
        self.assertEqual(parse("t 0 0.00"), ("T", 0, 0))
