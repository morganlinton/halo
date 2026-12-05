"""Rebuild the private completion demonstrations from archived predictions, without a model."""

import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

from ..score import read
from . import data, delivery_score, demo, field_score, score, varied


def verify_training(folder, source):
    info = json.loads((folder / "training.json").read_text())
    state = json.loads((folder / "trainer_state.json").read_text())
    if info["sha256"] != hashlib.sha256(source.read_bytes()).hexdigest() or info["rows"] != 270:
        raise ValueError("Practice records differ from the training log")
    if state["global_step"] != 15 or state["epoch"] != 1:
        raise ValueError("Training did not reach the scheduled update")
    if not re.fullmatch("[0-9a-f]{64}", (folder / "weights.txt").read_text().strip()):
        raise ValueError("Missing checkpoint fingerprint")


def check_repeat(folder):
    base = read(folder / "evidence/base.jsonl")
    repeat = [r for r in read(folder / "evidence/reason.jsonl") if r["id"].startswith("direct/")]
    return sum(a != b for a, b in zip(base, repeat, strict=True))


def replay(root, out, panels):
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as temp:
        for panel in panels:
            folder = root / panel
            if panel == "scope":
                source = Path(temp) / "scope"
                data.export(source)
                for order in data.ORDERS:
                    verify_training(folder / order, source / order / "vanilla.jsonl")
                result = score.report(folder)
            elif panel == "git":
                result = delivery_score.report(folder)
            else:
                source = Path(temp) / "field"
                varied.export(source)
                verify_training(folder / "evidence", source / "vanilla.jsonl")
                result = field_score.report(folder)
            actual = json.dumps(result, sort_keys=True, indent=2) + "\n"
            if actual != (folder / "report.json").read_text():
                raise ValueError(f"Archived score mismatch in {panel}")
            (out / (panel + ".json")).write_text(actual)
            (out / (panel + ".html")).write_text(demo.render(folder, git=panel == "git", stories=panel == "field"))
            yield panel, check_repeat(folder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--root", type=Path, default=Path(__file__).parent / "results")
    parser.add_argument("--panels", nargs="+", choices=["scope", "git", "field"], default=["scope", "git", "field"])
    args = parser.parse_args()
    for name, changes in replay(args.root, args.out, args.panels):
        sys.stdout.write(f"{name} matched. Original direct replies differing on repeat = {changes}\n")


if __name__ == "__main__":
    main()
