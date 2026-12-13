"""Replay every saved source decision and report each API and paired seed."""

import argparse
import gzip
import json
import sys
import tempfile
from pathlib import Path

from ..scale.report import contrast
from .run import ARMS, CONDITIONS, SEEDS, score
from .world import read


def summarize(root):
    families = {r["id"]: r["family"] for r in read("test")}
    runs = {}
    arms = {arm: {} for arm in ARMS}
    names = ["base", *(f"{arm}-{s}" for arm in ARMS for s in SEEDS)]
    for name in names:
        folder = root / name
        runs[name] = {}
        if name != "base":
            runs[name]["adapter"] = (folder / "weights.sha256").read_text().strip()
        for condition in CONDITIONS:
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "actions.jsonl"
                path.write_bytes(gzip.decompress((folder / (condition + ".jsonl.gz")).read_bytes()))
                result = score(path, condition)
            pairs = result.pop("pairs")
            runs[name][condition] = result
            if name != "base" and condition == "normal":
                arm, seed = name.split("-")
                arms[arm][int(seed)] = pairs
    return {"runs": runs, "primary": contrast(arms["plain"], arms["predict"], families)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(summarize(args.root), sort_keys=True, indent=2) + "\n")
