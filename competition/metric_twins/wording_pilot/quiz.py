"""Build the independently worded quiz and its four matched Glimmer training arms."""

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

from ..generate import dump_rows
from ..muse.prepare import render_training
from ..questions import messages
from ..spending import fingerprint
from .pilot import CONDITIONS, build
from .quiz_data import generate_quiz

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def assemble(practice, out, snapshot):
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp) / "experiment"
        root.mkdir()
        checks = build(practice, HERE / "reviewed.json", root / "training")
        quiz = root / "quiz"
        tasks = generate_quiz(quiz)
        inputs = root / "inputs"
        inputs.mkdir()
        dump_rows(inputs / "quiz.jsonl", [{"id": t["id"], "messages": messages(t)} for t in tasks])
        stats, training = {}, {}
        for condition in CONDITIONS:
            source = root / "training" / condition
            folder = inputs / condition
            expected = {arm: sha(source / (arm + ".jsonl")) for arm in ("vanilla", "paired")}
            stats[condition] = render_training(source, folder, snapshot, expected)
            for arm in ("vanilla", "paired"):
                name = f"{condition}/{arm}.jsonl"
                training[name] = sha(inputs / name)
        quiz_hash = sha(inputs / "quiz.jsonl")
        seal = {"test": fingerprint(quiz, "test"), "prompts": quiz_hash, "training": training}
        if json.loads((HERE / "seal.json").read_text()) != seal:
            raise ValueError("Rebuilt data differs from the frozen wording experiment")
        (inputs / "training.sha256").write_text("".join(f"{v}  {k}\n" for k, v in training.items()))
        (inputs / "quiz.sha256").write_text(f"{quiz_hash}  quiz.jsonl\n")
        (root / "tokens.json").write_text(json.dumps(stats, indent=2) + "\n")
        root.rename(out)
    return checks, stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("practice", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--snapshot")
    args = parser.parse_args()
    checks, stats = assemble(args.practice, args.out, args.snapshot)
    sys.stdout.write(f"72 practice pairs, {checks} practice checks, 24 quiz pairs, 192 quiz checks.\n")
    sys.stdout.write(json.dumps(stats, indent=2) + "\n")
