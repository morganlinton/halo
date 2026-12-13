"""Development sensitivity checks. Keep the same SQL, fixtures, schema and decoding."""

import argparse
import json
import sys
from pathlib import Path

from ..evaluate import score
from ..generate import dump_rows
from ..questions import messages
from ..spending import fingerprint
from .grade import rows
from .workflows import HERE, TOPICS, WORDS


def variants(root):
    if fingerprint(root, "dev") != json.loads((HERE / "seal.json").read_text())["dev"]:
        raise ValueError("Development inputs changed")
    tasks = {t["id"]: t for t in rows(root / "dev.jsonl")}
    result = []
    for prompt in rows(root / "prompts.jsonl"):
        t = tasks[prompt["id"]]
        if prompt["messages"] != messages(t):
            raise ValueError("Prompt mismatch")
        form = 1 - int(t["template_family"].split("-")[-1])
        stem, phrases = WORDS["dev"][form]
        phrase = phrases[TOPICS.index(t["topic"])][int(t["id"][-1])]
        alternate = stem.format(repo=t["contract"]["repository"], metric=phrase)
        result.append(dict(t, id="alternate/" + t["id"], question=alternate))
        if t["topic"] == "cost":
            result.append(dict(t, id="cents/" + t["id"], question=t["question"] + " Report the answer in cents."))
    return result


def evaluate(root, tasks, path):
    predictions = rows(path)
    if [t["id"] for t in tasks] != [r["id"] for r in predictions]:
        raise ValueError("Expected complete ordered predictions")
    reports = {}
    for variant in ("alternate", "cents"):
        chosen = [t for t in tasks if t["id"].startswith(variant + "/")]
        outputs = {r["id"]: r["output"] for r in predictions if r["id"].startswith(variant + "/")}
        reports[variant] = score(root, chosen, outputs)
    return reports


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dev", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--export", type=Path)
    action.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    tasks = variants(args.dev)
    if args.export:
        dump_rows(args.export, [{"id": t["id"], "messages": messages(t)} for t in tasks])
    else:
        sys.stdout.write(json.dumps(evaluate(args.dev, tasks, args.predictions), indent=2) + "\n")
