"""Draft paired wording with Token Factory and attach locally verified SQL after review."""

import argparse
import json
import os
import random
import string
import sys
import tempfile
import urllib.request
from datetime import date
from pathlib import Path

from ..evaluate import reference
from ..generate import dump_rows, export_training
from ..spending import fingerprint
from ..spending_v2.data import HERE, SPLITS, WORDING, varied_sql

PROMPT = Path(__file__).with_name("prompt.txt")
CONDITIONS = ("balanced_original", "balanced_new")
SCOPES = ("item_only", "whole_purchase")


def draft(model, output):
    if output.exists():
        raise FileExistsError(output)
    key = os.environ.get("NEBIUS_API_KEY")
    if not key:
        raise SystemExit("Set NEBIUS_API_KEY locally or use prompt.txt in the Token Factory playground.")
    request = {"model": model, "messages": [{"role": "user", "content": PROMPT.read_text()}], "max_tokens": 1800}
    url = "https://api.tokenfactory.us-north1.nebius.com/v1/chat/completions"
    with urllib.request.urlopen(
        urllib.request.Request(
            url,
            data=json.dumps(request).encode(),
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        ),
        timeout=100,
    ) as response:
        result = json.load(response)
    with output.open("x") as stream:
        json.dump({"request": request, "response": result}, stream, indent=2)
        stream.write("\n")


def validate(pairs):
    if not isinstance(pairs, list) or len(pairs) != len(WORDING["train"]):
        raise ValueError("Expected six reviewed pairs")
    used = set()
    for pair in pairs:
        if not isinstance(pair, dict) or set(pair) != set(SCOPES):
            raise ValueError("Expected two questions per pair")
        for question in pair.values():
            if not isinstance(question, str) or not question.strip():
                raise ValueError("Empty or non-text question")
            slots = [
                (name, fmt, conv) for _, name, fmt, conv in string.Formatter().parse(question) if name is not None
            ]
            if set(slots) != {("item", "", None), ("month", "", None)}:
                raise ValueError("Each question needs literal {month} and {item} slots")
            normalized = " ".join(question.casefold().split())
            if normalized in used:
                raise ValueError("Repeated question")
            used.add(normalized)


def build(corpus, reviewed, output):
    if output.exists():
        raise FileExistsError(output)
    if fingerprint(corpus, "train") != json.loads((HERE / "fingerprints.json").read_text())["train"]:
        raise ValueError("Training corpus differs from the frozen v2 records")
    pairs = json.loads(reviewed.read_text())["pairs"]
    validate(pairs)
    tasks = [json.loads(line) for line in (corpus / "train.jsonl").read_text().splitlines()]
    cells = len(SPLITS["train"][2]) * len(pairs)
    exports = {"balanced_original": [], "balanced_new": []}
    checks = 0
    for i, task in enumerate(tasks):
        idx, side = divmod(i, 2)
        family = int(task["template_family"].rsplit("-", 1)[1])
        style = (idx % cells + idx // cells) % 4
        sql = varied_sql(task, style, bool(side))
        for f in task["fixtures"]:
            if reference(corpus / f, sql) != reference(corpus / f, task["sql"]):
                raise ValueError(f"{task['id']} disagrees with its reference on {f}")
            checks += 1
        contract = task["contract"]
        question = pairs[family][SCOPES[side]].format(
            item=contract["product"], month=date.fromisoformat(contract["start_inclusive"]).strftime("%B %Y")
        )
        exports["balanced_original"].append({**task, "sql": sql})
        exports["balanced_new"].append({**task, "sql": sql, "question": question})
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / "exports"
        for name, rows in exports.items():
            folder = stage / name
            folder.mkdir(parents=True)
            dump_rows(folder / "tasks.jsonl", rows)
            export_training(folder, rows, random.Random(73))
        stage.rename(output)
    return checks


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    d = commands.add_parser("draft")
    d.add_argument("model")
    d.add_argument("output", type=Path)
    b = commands.add_parser("build")
    b.add_argument("corpus", type=Path)
    b.add_argument("reviewed", type=Path)
    b.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "draft":
        draft(args.model, args.output)
    else:
        checks = build(args.corpus, args.reviewed, args.output)
        sys.stdout.write(f"72 training pairs per condition; {checks} fixture checks passed.\n")
