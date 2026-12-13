"""Rebuild all reported scores, verify practice and independently run the exported programs."""

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

import yaml

from ...probe import write
from . import check_python, installed_score, score
from .practice import lessons

ROOT = Path(__file__).parent / "results"
SEEDS = (41, 73, 107)
PRIMARY = ["base", "previous", *[f"{a}-{s}" for s in SEEDS for a in ("ordinary", "recovery")]]
BLIND = [f"recovery-{s}-blind" for s in SEEDS]
INSTALLED = [
    "base",
    "previous",
    "ordinary-41",
    "recovery-41",
    "recovery-41-blind",
    "ordinary-73",
    "recovery-73",
    "ordinary-107",
    "recovery-107",
]


def read(path):
    return json.loads(path.read_text())


def match(path, data):
    if read(path) != json.loads(json.dumps(data)):
        raise ValueError(f"Mismatch in {path}")


def practice(root, partial):
    info = read(root / "training.json")
    settings = None
    weights = set()
    with tempfile.TemporaryDirectory() as tmp:
        for arm in ("ordinary", "recovery"):
            path = Path(tmp) / arm
            write(path, lessons(arm == "recovery"))
            if hashlib.sha256(path.read_bytes()).hexdigest() != info[arm]["sha256"]:
                raise ValueError("Practice digest differs")
            for seed in SEEDS:
                folder = root / f"{arm}-{seed}"
                if partial and not (folder / "trainer_state.json").exists():
                    continue
                state = read(folder / "trainer_state.json")
                cfg = yaml.safe_load((folder / "config.yaml").read_text())
                if (
                    state["epoch"] != 1
                    or state["global_step"] != 12
                    or cfg.pop("seed") != seed
                    or cfg.pop("data_seed") != seed
                ):
                    raise ValueError("Incomplete or mismatched training")
                if not cfg.pop("dataset")[0].endswith("/" + arm + "/vanilla.jsonl"):
                    raise ValueError("Wrong practice arm")
                for key in ("output_dir", "run_name"):
                    cfg.pop(key, None)
                if settings is not None and cfg != settings:
                    raise ValueError("Different training recipe")
                settings = cfg
                digest = (folder / "weights.sha256").read_text().strip()
                if len(bytes.fromhex(digest)) != 32 or digest in weights:
                    raise ValueError("Bad or duplicate digest")
                weights.add(digest)


def verify(root, installed, partial, record):
    if not installed:
        practice(root, partial)
        if not partial:
            from .compare import compare  # noqa: PLC0415

            match(root / "comparison.json", compare(root))
    else:
        root = root / "installed"
    for name in INSTALLED if installed else PRIMARY + BLIND:
        path = root / (name + ".jsonl")
        if not path.exists() and (partial or (installed and name in INSTALLED[5:])):
            sys.stdout.write(f"Absent {name}\n")
            continue
        result = (installed_score if installed else score).report(path)
        match(path.with_suffix(".json"), result)
        check = check_python.check(path, installed)
        dest = root / (name + "-python.json")
        if record and not dest.exists():
            dest.write_text(json.dumps(check, indent=2, sort_keys=True) + "\n")
        match(dest, check)
        sys.stdout.write(f"Matched {name}. Additional examples passed on {check['additional_passes']} tasks.\n")
        sys.stdout.flush()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--installed", action="store_true")
    parser.add_argument("--partial", action="store_true")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    verify(ROOT, args.installed, args.partial, args.record)
