"""Score exact values, relevance checks and sensitivity to irrelevant examples."""

import json
import re
import sys
from pathlib import Path

from ..design import hashes
from .design import EXAMPLES, cases


def parse(text, work):
    text = text.strip()
    if work:
        text = re.sub(r"^answer\s*:?\s*", "", text.split("\n")[-1], flags=re.I)
    return int(text) if re.fullmatch(r"[+-]?[0-9]{1,32}", text) else None


def flags(v):
    if None in v:
        return ["invalid"]
    a, x, y, b, u, w = v
    return [
        k
        for k, bad in [
            ("ignored", a == x or b == w),
            ("distracted", a != y or b != u),
            ("route", a == b or x == u or y == w),
        ]
        if bad
    ]


def panel(mode, values, gold, limit):
    solved = []
    flagged = []
    bad = correct = copied = 0
    example = EXAMPLES[mode]
    for i in range(8):
        for j in range(limit):
            key = f"{i}/{j}"
            ids = [f"{mode}/{key}/{r}/{e}" for r in range(2) for e in range(3)]
            v = [values[k] for k in ids]
            hits = sum(x == gold[k] for x, k in zip(v, ids, strict=True))
            correct += hits
            bad += v.count(None)
            if example:
                copied += sum(x is not None and abs(x) in (*example, sum(example)) for x in v)
            if hits == 6:
                solved.append(key)
            reasons = flags(v)
            if reasons:
                flagged.append([key, reasons])
    false = len(set(solved) & {k for k, _ in flagged})
    return {
        "complete": len(solved),
        "correct": correct,
        "invalid": bad,
        "example_number": copied,
        "flagged": len(flagged),
        "false": false,
        "missed": 8 * limit - len(solved) - len(flagged) + false,
        "solved": solved,
        "reasons": flagged,
    }


def score(rows):
    gold = {p["id"]: v for p, v in cases()}
    if [r["id"] for r in rows] != list(gold):
        raise ValueError("Changed question sequence")
    v = {r["id"]: parse(r["output"], r["id"].startswith("work/")) for r in rows}
    result = {m: panel(m, v, gold, 2 if m == "work" else 6) for m in EXAMPLES}
    result["matched"] = panel("none", v, gold, 2)
    result["strict"] = sorted(set.intersection(*(set(result[m]["solved"]) for m in ("none", "low", "high"))))
    pairs = [(x, v["high/" + k[4:]]) for k, x in v.items() if k.startswith("low/")]
    result["invalid_comparisons"] = sum(None in p for p in pairs)
    result["changed"] = sum(a != b for a, b in pairs if None not in (a, b))
    return result


def run(folder):
    expected = hashes()
    del expected["selected"]
    if json.loads((folder / "weights.json").read_text()) != expected:
        raise ValueError("Changed adapters")
    return {
        m: score([json.loads(s) for s in (folder / (m + ".jsonl")).read_text().splitlines()])
        for m in ["base", *expected]
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(run(Path(sys.argv[1])), indent=2) + "\n")
