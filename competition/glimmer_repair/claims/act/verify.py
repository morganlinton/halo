"""Regenerate the practice bytes and replay the archived decisions without GPU access."""

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

from ..probe import write
from .audit import audit
from .command_demo import ARMS
from .compare import score
from .diagnose import diagnose
from .parity import report as parity
from .practice import lessons


def match(path, value):
    if json.loads(path.read_text()) != json.loads(json.dumps(value)):
        raise ValueError(f"Result changed in {path.name}")


def verify(root, include_command):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "practice.jsonl"
        write(path, lessons())
        if hashlib.sha256(path.read_bytes()).hexdigest() != (root / "practice.sha256").read_text().strip():
            raise ValueError("Practice records changed")
    state = json.loads((root / "trainer_state.json").read_text())
    if state["global_step"] != 11 or state["epoch"] != 1:
        raise ValueError("Training was incomplete")
    for name in ("base", "trained"):
        path = root / (name + ".jsonl")
        match(root / (name + ".json"), audit(path))
        match(root / (name + "-changes.json"), diagnose(path))
    sys.stdout.write("Practice digest, training length and both pilot replays matched.\n")
    if include_command:
        for name in ARMS:
            path = root / "command" / (name + ".jsonl")
            _, result = score(path, name.endswith("-guard"))
            match(path.with_suffix(".json"), result)
        for name in ("base", "trained"):
            match(root / "command" / (name + "-parity.json"), parity(root / "command" / (name + ".jsonl")))
        sys.stdout.write("All four library and command replays matched.\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--command", action="store_true")
    args = parser.parse_args()
    verify(Path(__file__).parent / "results", args.command)
