"""Record token budgets and reject truncated practice before training."""

import hashlib
import json
import sys
from pathlib import Path

from transformers import AutoTokenizer

from ....muse.predict import MODEL, REVISION, TEMPLATE


def main(root, out, arms=("ordinary", "recovery")):
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    tok.chat_template = TEMPLATE.read_text()
    report = {}
    for arm in arms:
        path = root / arm / "vanilla.jsonl"
        lengths = []
        for line in path.read_text().splitlines():
            turns = json.loads(line)["messages"]
            text = tok.apply_chat_template(turns, tokenize=False)
            marker = "<|start|>assistant to=user<|message|>"
            if text.count(marker) != 1 or marker + turns[-1]["content"] not in text:
                raise ValueError("Unexpected target")
            lengths.append(len(tok.encode(text, add_special_tokens=False)))
        if len(lengths) != 216 or max(lengths) > 1024:
            raise ValueError("Practice count or length changed")
        report[arm] = {
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "tokens": sum(lengths),
            "longest": max(lengths),
            "rows": len(lengths),
        }
    out.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
