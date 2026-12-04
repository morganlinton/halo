"""Change only the decision vocabulary, then separately ask for a short named action."""

import argparse
import json
import re
import sys
from pathlib import Path

from .audit_cases import prompts, records
from .build import RULES, SYSTEM, encode, evaluation
from .score import ARMS, SEEDS, action, read, score

CODES = {"D": "M", "E": "S", "S": "D", "M": "E"}
WORDS = {"D": "summarize", "E": "estimate", "S": "assignment", "M": "outcomes"}


def rules(mapping):
    head = RULES.replace("one letter", "one word" if mapping == WORDS else "one letter")
    return re.sub(r"\b[DESM]\b", lambda match: mapping[match[0]], head)


def prepare(path):
    rows = []
    for tag, mapping in [("rotated", CODES), ("words", WORDS)]:
        for x in evaluation():
            rows.append(
                {
                    "id": tag + "/" + x["id"],
                    "messages": [
                        {"role": "system", "content": SYSTEM},
                        {"role": "user", "content": rules(mapping) + "\n" + x["text"]},
                    ],
                }
            )
    path.write_bytes(encode(rows) + prompts())


def decode(raw, mapping):
    reverse = {v.upper(): k for k, v in mapping.items()}
    return reverse.get(raw.strip().upper(), "?")


def compare(first, second):
    results = {}
    for name in ["base"] + [f"{arm}-{s}" for s in SEEDS for arm in ARMS]:
        original = read(first / (name + ".jsonl"))
        out = read(second / (name + ".jsonl"))
        if set(out) != (
            {tag + "/" + k for tag in ("rotated", "words") for k in original} | {x["id"] for x in records()}
        ):
            raise ValueError("Missing transfer outputs")
        reports = [score(original)]
        detail = {}
        for tag, mapping in [("rotated", CODES), ("words", WORDS)]:
            answers = {k: decode(out[tag + "/" + k], mapping) for k in original}
            report = score(answers)
            report["same_decision"] = sum(answers[k] != "?" and answers[k] == action(original[k]) for k in original)
            if tag == "rotated":
                report["same_valid_letter"] = sum(
                    action(out[tag + "/" + k]) != "?" and action(out[tag + "/" + k]) == action(original[k])
                    for k in original
                )
            detail[tag] = report
            reports.append(report)
        detail["passed_all"] = sorted(set.intersection(*(set(r["passed"]) for r in reports)))
        wrong = [x["id"] for x in records() if action(out[x["id"]]) != x["answer"]]
        detail["reconciliation"] = {
            "wrong": wrong,
            "correct": len(records()) - len(wrong),
            "pairs": len(records()) // 2 - len({k.split("/")[0] for k in wrong}),
            "unsupported_estimate": sum(action(out[x["id"]]) == "E" and x["answer"] in ("S", "M") for x in records()),
        }
        results[name] = detail
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--original", type=Path)
    a = p.parse_args()
    if a.original:
        sys.stdout.write(json.dumps(compare(a.original, a.path), indent=2) + "\n")
    else:
        prepare(a.path)
