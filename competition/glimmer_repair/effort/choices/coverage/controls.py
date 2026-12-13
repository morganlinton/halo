"""Bundle the frozen goal changes and separate four-demonstration controls."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

from ..evidence.score import read
from . import ledger, switch
from .build import ARMS, SYSTEM, corpus, encode, evidence, target, truth

INSTRUCTIONS = {
    "direct": "Return exactly COMPLETE or MISSING.",
    "witness": "List the uncovered roster IDs separated by spaces and finish with MISSING. When every ID is covered return NONE COMPLETE.",
    "sources": "Return only the letters of all sources that establish the requested field, separated by spaces. Include redundant sources. If no source qualifies return NONE.",
}


def examples():
    rows = corpus(False)
    chosen = []
    for k, n in [(3, 0), (4, 1), (5, 2), (4, 0)]:
        chosen.append(
            next(
                x
                for x in rows
                if len(x["feeds"]) == k
                and len(truth(x)[1]) == n
                and x["id"].split("/")[0] not in {y["id"].split("/")[0] for y in chosen}
            )
        )
    return chosen


def prepare(root):
    root.mkdir(parents=True, exist_ok=False)
    hashes = {}
    for arm in ARMS:
        prefix = [{"role": "system", "content": SYSTEM}]

        def question(text, mode=arm):
            return {"role": "user", "content": "\n".join([switch.GUIDE, INSTRUCTIONS[mode], text])}

        for row in examples():
            prefix.extend([question(evidence(row)), {"role": "assistant", "content": target(row, arm)}])
        original = [
            {
                "id": x["id"],
                "messages": [
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": "\n".join([switch.GUIDE, switch.FORM[arm], switch.text(x)])},
                ],
            }
            for x in switch.records()
        ]
        if (
            hashlib.sha256(encode(original)).hexdigest()
            != json.loads(Path(__file__).with_name("switch.json").read_text())[arm + "-probe.jsonl"]
        ):
            raise ValueError("Changed switch prompts")
        combined = [{**x, "id": "switch/" + x["id"]} for x in original]
        for tag, data, render in [
            ("examples", corpus(True), evidence),
            ("switch-examples", switch.records(), switch.text),
        ]:
            for x in data:
                combined.append({"id": tag + "/" + x["id"], "messages": prefix + [question(render(x))]})
        expected = json.loads(Path(__file__).with_name("controls.json").read_text())[arm + "-probe.jsonl"]
        if hashlib.sha256(encode(combined)).hexdigest() != expected:
            raise ValueError("Changed prompt controls")
        for x in ledger.records():
            combined.append(
                {
                    "id": "ledger/" + x["id"],
                    "messages": [
                        {"role": "system", "content": SYSTEM},
                        {"role": "user", "content": "\n".join([switch.GUIDE, switch.FORM[arm], switch.text(x)])},
                    ],
                }
            )
            combined.append({"id": "ledger-examples/" + x["id"], "messages": prefix + [question(switch.text(x))]})
        path = root / (arm + "-probe.jsonl")
        path.write_bytes(encode(combined))
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


def unpack(source, dest):
    for f in source.glob("*.jsonl"):
        buckets = {name: [] for name in ("switch", "examples", "switch-examples", "ledger", "ledger-examples")}
        for key, value in read(f).items():
            tag, ident = key.split("/", 1)
            buckets[tag].append({"id": ident, "output": value})
        for name, rows in buckets.items():
            folder = dest / name
            folder.mkdir(parents=True, exist_ok=True)
            (folder / f.name).write_bytes(encode(rows))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--unpack-to", type=Path)
    args = p.parse_args()
    if args.unpack_to:
        unpack(args.root, args.unpack_to)
    else:
        sys.stdout.write(json.dumps(prepare(args.root), indent=2) + "\n")
