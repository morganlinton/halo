"""Rebuild the study training files locally and check every recorded training digest."""

import argparse
import hashlib
import tempfile
from pathlib import Path

from ...generate import dump_rows
from ..choices.build import SYSTEM
from .binding import data as binding
from .contracts import data as contracts
from .policy_sql import data as policy
from .policy_sql.clarify.verifier.data import write_training
from .policy_sql.variety import data as variety
from .replay_studies import HERE, read
from .retry_lab import data as retry
from .witness.scope_score import read as records


def export(dest):
    dest.mkdir()
    for study, module in [
        ("contracts", contracts),
        ("retry_lab", retry),
        ("binding", binding),
        ("policy_sql", policy),
        ("policy_sql/variety", variety),
    ]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "build"
            if module is contracts:
                module.build(root)
            else:
                module.build(root, [])
            for arm in module.ARMS:
                rows = records(root / (arm + ".jsonl"))
                for row in rows:
                    row["messages"].insert(0, {"role": "system", "content": SYSTEM})
                folder = dest / study / arm
                folder.mkdir(parents=True)
                path = folder / "vanilla.jsonl"
                dump_rows(path, rows)
    (dest / "policy_sql/clarify").mkdir()
    write_training(dest / "policy_sql/clarify/verifier")
    for path in sorted(dest.rglob("*.jsonl")):
        study = path.parent.parent.relative_to(dest)
        arm = path.parent.name
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        for seed in ("41", "42", "43"):
            expected = read(HERE / study / "results" / seed / "training.json")[arm]["sha256"]
            if digest != expected:
                raise ValueError(f"Training file differs for {study}/{arm}/{seed}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_directory", type=Path)
    args = parser.parse_args()
    export(args.new_directory)
