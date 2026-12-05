"""Check the actual chat template and token lengths inside the training image."""

import hashlib
import json
import sys
from pathlib import Path

from transformers import AutoTokenizer

from ..muse.predict import MODEL, REVISION, TEMPLATE


def main(path, out):
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    tok.chat_template = TEMPLATE.read_text()
    lengths = []
    for line in path.read_text().splitlines():
        turns = json.loads(line)["messages"]
        text = tok.apply_chat_template(turns, tokenize=False)
        marker = "<|start|>assistant to=user<|message|>"
        if text.count(marker) != 1 or marker + turns[-1]["content"] not in text:
            raise ValueError("Bad assistant target")
        lengths.append(len(tok.encode(text, add_special_tokens=False)))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if (
        len(lengths) != 270
        or max(lengths) > 1024
        or digest
        not in {
            "c5ddef30154dc410e805d61efc8ec8c3cc5e4a9d70199c1856c4e6b03d02b06c",
            "b3429047bd01419df030faf67e42897a6987bdbe8165f34fea5b171c749b6914",
        }
    ):
        raise ValueError("Unexpected lessons")
    out.write_text(
        json.dumps({"rows": len(lengths), "tokens": sum(lengths), "longest": max(lengths), "sha256": digest}, indent=2)
        + "\n"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
