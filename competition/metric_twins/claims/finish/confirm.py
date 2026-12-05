"""Repeat the fixed direct comparison and separate inference stability from training variability."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from ..probe import write
from ..score import read
from .data import prompt
from .field import field
from .repair import repair
from .transfer_score import measure


def questions(root):
    rows = field() + repair()
    write(root / "confirm.jsonl", [{"id": t["id"], "messages": prompt(t, "evidence")} for t in rows])


def score(path):
    rows = read(path)
    if len(rows) != 84:
        raise ValueError("Expected 48 story and 36 execution replies")
    return {"field": measure(field(), rows[:48], "direct"), "repair": measure(repair(), rows[48:], "direct")}


def predict(source, dest, weights=""):
    code = "from competition.metric_twins.effort.audit.prompt_check.channel.predict import main;import sys;main(sys.argv[1],sys.argv[2],sys.argv[3] or None,1024,direct_only=True)"
    subprocess.run([sys.executable, "-u", "-c", code, source, dest, weights], check=True)


def report(root):
    folder = root / "confirm"
    results = {}
    different = {}
    for name in ("base", "selected"):
        original = read(root / "field/evidence" / ("base.jsonl" if name == "base" else "trained.jsonl"))
        ids = {"direct/" + t["id"] for t in repair()}
        original.extend(
            r
            for r in read(root / "transfer" / ("base.jsonl" if name == "base" else "trained.jsonl"))
            if r["id"] in ids
        )
        for i in range(3):
            key = f"{name}{i}"
            path = folder / (key + ".jsonl")
            results[key] = score(path)
            different[key] = sum(a != b for a, b in zip(original, read(path), strict=True))
    for seed in (73, 107):
        path = folder / str(seed)
        results[str(seed)] = score(path / "answers.jsonl")
        state = json.loads((path / "trainer_state.json").read_text())
        if state["global_step"] != 15 or state["epoch"] != 1:
            raise ValueError("Incomplete replication")
    return {"scores": results, "different_from_original": different}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "evaluate", "report"])
    parser.add_argument("path", type=Path)
    parser.add_argument("--adapter", type=Path)
    args = parser.parse_args()
    if args.action == "report":
        sys.stdout.write(json.dumps(report(args.path), indent=2, sort_keys=True) + "\n")
        return
    args.path.mkdir(parents=True)
    questions(args.path)
    if args.action == "evaluate":
        path = args.path / "answers.jsonl"
        predict(args.path / "confirm.jsonl", path, args.adapter or "")
        result = json.dumps(score(path), indent=2, sort_keys=True) + "\n"
        (args.path / "scores.json").write_text(result)
        sys.stdout.write(result)


if __name__ == "__main__":
    main()
