"""Run the same short science and formatting check on Glimmer and the selected adapter."""

import argparse
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path

from .....effort.audit.prompt_check.channel.predict import main as predict
from ....finish.regression import prepare, report
from ...evidence.run import digest


def compare(root, weights, cache):
    if digest(weights / "adapter_model.safetensors") != (weights / "weights.sha256").read_text().strip():
        raise ValueError("Changed weights")
    prepare(root, cache)
    for name, adapter in (("base", None), ("selected", str(weights))):
        with redirect_stdout(sys.stderr):
            predict(root / "questions.jsonl", root / (name + ".jsonl"), adapter, 32, direct_only=True)
    return report(root, ("base", "selected"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("weights", type=Path)
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    sys.stdout.write(json.dumps(compare(args.out, args.weights, args.cache), indent=2, sort_keys=True) + "\n")
