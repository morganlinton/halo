"""Small general checks. Persist answer labels and predictions, never the ARC question text."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

from ..probe import write
from ..score import read

MODELS = ("base", "decision", "evidence", "varied")


def formats():
    rows = []
    for i in range(8):
        for name, task, answer in [
            ("sum", f"Return only the integer sum of {17 + i} and {31 + i}.", str(48 + 2 * i)),
            ("case", f"Convert item{i} to uppercase. Output only the converted text.", f"ITEM{i}"),
            ("index", f"Given Python x = [{i}, {i + 2}, {i + 4}], return only the integer value of x[1].", str(i + 2)),
            ("copy", f"Repeat exactly the text in brackets without the brackets: [ready-{i}]", f"ready-{i}"),
        ]:
            rows.append(({"id": f"format-{name}-{i}", "messages": [{"role": "user", "content": task}]}, answer))
    return rows


def prepare(root, cache=None):
    if cache:
        prompts = json.loads((cache / "arc-prompts.json").read_text())
        answers = json.loads((cache / "arc-keys.json").read_text())
    else:
        from ...release.evaluate import science_questions  # noqa: PLC0415

        prompts, answers = science_questions()
    if len(prompts) != 32 or {r["id"] for r in prompts} != set(answers):
        raise ValueError("Unexpected ARC sample")
    for row, answer in formats():
        prompts.append(row)
        answers[row["id"]] = answer
    root.mkdir(parents=True)
    path = root / "questions.jsonl"
    write(path, prompts)
    (root / "key.json").write_text(
        json.dumps(
            {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "answers": answers}, sort_keys=True, indent=2
        )
        + "\n"
    )


def report(root, models=MODELS):
    answers = json.loads((root / "key.json").read_text())["answers"]
    out = {}
    for name in models:
        rows = read(root / (name + ".jsonl"))
        if len(rows) != len(answers) or {r["id"] for r in rows} != {"direct/" + k for k in answers}:
            raise ValueError("Incomplete regression predictions")
        out[name] = {}
        for prefix in ("arc", "format"):
            subset = [r for r in rows if r["id"].startswith("direct/" + prefix + "-")]
            errors = [
                r["id"]
                for r in subset
                if r["capped"] or not r["found"] or r["output"].strip() != answers[r["id"].split("/", 1)[1]]
            ]
            out[name][prefix] = {
                "total": len(subset),
                "correct": len(subset) - len(errors),
                "capped": sum(r["capped"] for r in subset),
                "errors": errors,
            }
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "score"])
    parser.add_argument("root", type=Path)
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.root, args.cache)
    else:
        sys.stdout.write(json.dumps(report(args.root), sort_keys=True, indent=2) + "\n")
