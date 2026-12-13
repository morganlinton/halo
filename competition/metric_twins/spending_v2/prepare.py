"""Verify the v2 seal before rendering Glimmer's training turns and prompt-only quiz."""

import argparse
import json
from pathlib import Path

from ..muse.prepare import prepare
from .data import HERE, hashes


def render(corpus, out, snapshot):
    record = json.loads((HERE / "fingerprints.json").read_text())
    if hashes(corpus) != record:
        raise ValueError("Input corpus differs from the v2 seal")
    for style in ("uniform", "varied"):
        prepare(corpus, out / style, snapshot, training=corpus / style, expected=record[style])
    if (out / "uniform/quiz.jsonl").read_bytes() != (out / "varied/quiz.jsonl").read_bytes():
        raise ValueError("Conditions do not share one quiz")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--snapshot")
    args = parser.parse_args()
    render(args.corpus, args.out, args.snapshot)
