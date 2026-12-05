"""Complete the original worked-prompt comparison after observing seed 41."""

import argparse
import json
import sys
import tempfile
from pathlib import Path

from ..grade import grade, rows
from ..reserved import predict, prepare, verify
from .quiz import GUIDE
from .report import HERE, summarize


def replicate(folder, adapters):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "old"
        prepare(root)
        tasks = rows(root / "test.jsonl")
        worked = root / "worked"
        if adapters:
            verify(adapters)
            folder.mkdir(parents=True)
            worked.mkdir()
            prompts = rows(root / "prompts.jsonl")
            for r in prompts:
                r["messages"][0]["content"] = GUIDE + "\n\n" + r["messages"][0]["content"]
            (worked / "prompts.jsonl").write_text("".join(json.dumps(r) + "\n" for r in prompts))
        result = {}
        for seed in (41, 42, 43):
            for arm in ("vanilla", "paired"):
                name = f"{arm}-{seed}"
                path = (HERE / "results" if seed == 41 else folder) / f"original-worked-{name}.jsonl"
                if adapters and seed != 41:
                    local = root / (name + ".jsonl")
                    predict(worked, local, adapters / name, 41)
                    path.write_bytes(local.read_bytes())
                result[name] = summarize(tasks, grade(root, path, "test"))
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--adapters", type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(replicate(args.folder, args.adapters), indent=2) + "\n")
