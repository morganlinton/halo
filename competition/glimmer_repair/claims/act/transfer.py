"""Compare the two policies in a fresh interpreter with the extracted source on its import path."""

import argparse
from pathlib import Path

from .command import sessions
from .guard import guarded
from .run import decoder, load_base, rollout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("adapter", type=Path)
    args = parser.parse_args()
    tok, model = load_base()
    for name, weights in [("base", None), ("trained", args.adapter)]:
        choose = decoder(tok, model, weights)
        rollout(args.out / (name + ".jsonl"), choose, states=sessions())
        with (args.out / (name + "-guard.attempts.jsonl")).open("x") as log:
            rollout(args.out / (name + "-guard.jsonl"), guarded(choose, log), states=sessions())


if __name__ == "__main__":
    main()
