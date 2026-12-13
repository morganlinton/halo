"""Rebuild the private completion demonstrations from archived predictions, without a model."""

import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

import yaml

from ..score import read
from . import (
    agreement,
    changes,
    confirm,
    crossover,
    data,
    delivery_score,
    demo,
    escalate,
    field_score,
    overlap,
    overview,
    regression,
    score,
    summary,
    transfer_score,
    varied,
)


def verify_training(folder, source):
    info = json.loads((folder / "training.json").read_text())
    state = json.loads((folder / "trainer_state.json").read_text())
    if info["sha256"] != hashlib.sha256(source.read_bytes()).hexdigest() or info["rows"] != 270:
        raise ValueError("Practice records differ from the training log")
    if state["global_step"] != 15 or state["epoch"] != 1:
        raise ValueError("Training did not reach the scheduled update")
    if not re.fullmatch("[0-9a-f]{64}", (folder / "weights.txt").read_text().strip()):
        raise ValueError("Missing checkpoint fingerprint")


def training_settings(folder, seed):
    config = yaml.safe_load((folder / "config.yaml").read_text())
    if config.pop("seed") != seed or config.pop("data_seed") != seed:
        raise ValueError("Unexpected training seed")
    for key in ("dataset", "output_dir", "run_name"):
        config.pop(key, None)
    return config


def verify_replications(root):
    original = root / "field/evidence"
    repeated = root / "confirm"
    if json.loads((original / "training.json").read_text()) != json.loads((repeated / "training.json").read_text()):
        raise ValueError("Different practice inputs")
    settings = training_settings(original, 41)
    weights = {(original / "weights.txt").read_text().strip()}
    for seed in (73, 107):
        folder = repeated / str(seed)
        if training_settings(folder, seed) != settings:
            raise ValueError("Different training configuration")
        digest = (folder / "weights.txt").read_text().strip()
        if not re.fullmatch("[0-9a-f]{64}", digest) or digest in weights:
            raise ValueError("Invalid or repeated checkpoint fingerprint")
        weights.add(digest)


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
    for name, differences in replay(args.root, args.out, args.panels):
        sys.stdout.write(f"{name} matched. Original direct replies differing on repeat = {differences}\n")
    if set(args.panels) == {"scope", "git", "field"}:
        for name, fn in [
            ("crossover", lambda: crossover.report(args.root)),
            ("overlap", overlap.report),
            ("transfer", lambda: transfer_score.report(args.root)),
            ("agreement", lambda: agreement.report(args.root)),
            ("changes", lambda: changes.report(args.root)),
            ("summary", lambda: summary.report(args.root)),
            ("escalate", lambda: escalate.report(args.root)),
        ]:
            text = json.dumps(fn(), indent=2, sort_keys=True) + "\n"
            if text != (args.root / (name + ".json")).read_text():
                raise ValueError(name + " changed")
            (args.out / (name + ".json")).write_text(text)
        verify_replications(args.root)
        confirmation = json.dumps(confirm.report(args.root), indent=2, sort_keys=True) + "\n"
        if confirmation != (args.root / "confirm/report.json").read_text():
            raise ValueError("Confirmation changed")
        (args.out / "confirm.json").write_text(confirmation)
        general = json.dumps(regression.report(args.root / "general"), indent=2, sort_keys=True) + "\n"
        if general != (args.root / "general/report.json").read_text():
            raise ValueError("General probe changed")
        (args.out / "general.json").write_text(general)
        (args.out / "repair.html").write_text(demo.render(args.root / "transfer", executed=True), encoding="utf-8")
        (args.out / "index.html").write_text(overview.page(args.root), encoding="utf-8")


if __name__ == "__main__":
    main()
