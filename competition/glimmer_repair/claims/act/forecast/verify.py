"""Recompute both studies from traces or run the same checks on a fresh reproduction."""

import argparse
import json
import sys
import tempfile
from pathlib import Path

import yaml

from ..evidence.run import digest
from . import follow_score, score
from .audit import audit, read
from .follow import ALL
from .practice import prepare
from .tasks import ROOT, SEEDS


def validate_direct(root):
    follow = root / "follow"
    info = read(follow / "training.json")
    original = read(root / "training.json")
    if any(info[a] != v for a, v in original.items()):
        raise ValueError("Training metadata changed")
    if max(v["tokens"] for v in info.values()) / min(v["tokens"] for v in info.values()) > 1.05:
        raise ValueError("Direct control unmatched")
    with tempfile.TemporaryDirectory() as tmp:
        prepare(Path(tmp), ALL)
        for a in ALL:
            if digest(Path(tmp) / a / "vanilla.jsonl") != info[a]["sha256"]:
                raise ValueError("Changed practice")
    hashes = set()
    for seed in SEEDS:
        configs = []
        for arm in ALL:
            folder = (follow if arm == "direct" else root) / f"{arm}-{seed}"
            state = read(folder / "trainer_state.json")
            cfg = yaml.safe_load((folder / "config.yaml").read_text())
            if state["global_step"] != 10 or state["epoch"] != 1 or cfg["seed"] != seed or cfg["data_seed"] != seed:
                raise ValueError("Wrong training run")
            if not cfg.pop("dataset")[0].endswith(f"/{arm}/vanilla.jsonl"):
                raise ValueError("Wrong arm")
            for key in ("output_dir", "run_name"):
                cfg.pop(key, None)
            configs.append(cfg)
            sha = bytes.fromhex((folder / "weights.sha256").read_text())
            if len(sha) != 32 or sha in hashes:
                raise ValueError("Repeated or malformed checkpoint digest")
            hashes.add(sha)
        if any(c != configs[0] for c in configs):
            raise ValueError("Unmatched configurations")


def totals(root):
    result = {}
    for arm in ALL:
        by_suite = {}
        for seed in SEEDS:
            name = f"{arm}-{seed}.json"
            first = read((root / "follow" if arm == "direct" else root) / name)
            second = read(root / "follow" / ("scope-" + name))
            for suite, values in {**first["totals"], **second["totals"]}.items():
                counts = by_suite.setdefault(suite, {})
                for k, v in {**values, **second["scope"].get(suite, {})}.items():
                    counts[k] = counts.get(k, 0) + v
        result[arm] = by_suite
    return result


def verify(root, record):
    score.main(root, record)
    follow_score.main(root / "follow", record)
    validate_direct(root)
    result = audit(root)
    result["totals"] = totals(root)
    path = root / "audit.json"
    if record and not path.exists():
        path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    if read(path) != result:
        raise ValueError("Audit mismatch")
    sys.stdout.write(json.dumps(result["decision"]) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT / "results")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    verify(args.root, args.record)
