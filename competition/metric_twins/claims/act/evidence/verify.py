"""Rebuild both curricula, audit the training records and execute the saved Python repairs."""

import argparse
import json
import sys
import tempfile
from pathlib import Path

import yaml

from .practice import ARMS, SEEDS, prepare
from .run import digest
from .score import confirm, report
from .world import ROOT, sessions

RESULTS = ROOT / "results"
MODES = ("", "-blind", "-infer")


def read(path):
    return json.loads(path.read_text())


def check(path, value, record):
    if record and not path.exists():
        path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    if read(path) != value:
        raise ValueError(f"Mismatch in {path}")


def training(root, partial):
    info = read(root / "training.json")
    configs = []
    weights = set()
    with tempfile.TemporaryDirectory() as tmp:
        prepare(Path(tmp))
        for arm in ARMS:
            data = Path(tmp) / arm / "vanilla.jsonl"
            if digest(data) != info[arm]["sha256"] or info[arm]["rows"] != 360 or info[arm]["longest"] > 1024:
                raise ValueError("Practice bytes or length differ")
            for seed in SEEDS:
                folder = root / f"{arm}-{seed}"
                if partial and not (folder / "weights.sha256").exists():
                    continue
                cfg = yaml.safe_load((folder / "config.yaml").read_text())
                state = read(folder / "trainer_state.json")
                if state["epoch"] != 1 or state["global_step"] != 20:
                    raise ValueError("Wrong training length")
                if (
                    cfg.pop("seed") != seed
                    or cfg.pop("data_seed") != seed
                    or not cfg.pop("dataset")[0].endswith("/" + arm + "/vanilla.jsonl")
                ):
                    raise ValueError("Wrong seed or dataset")
                for key in ("output_dir", "run_name"):
                    cfg.pop(key, None)
                configs.append(cfg)
                sha = (folder / "weights.sha256").read_text().strip()
                if len(bytes.fromhex(sha)) != 32 or sha in weights:
                    raise ValueError("Duplicate or malformed adapter digest")
                weights.add(sha)
    if any(c != configs[0] for c in configs) or abs(info["direct"]["tokens"] / info["compare"]["tokens"] - 1) > 0.05:
        raise ValueError("Unmatched training")


def decision(reports):
    result = {}
    for seed in SEEDS:
        a, b = [reports[f"{arm}-{seed}"] for arm in ARMS]
        won = set(b["complete"]) - set(a["complete"])
        lost = set(a["complete"]) - set(b["complete"])
        result[str(seed)] = {
            "tickets_gained": sorted(won),
            "tickets_lost": sorted(lost),
            "verified_delta": b["totals"]["verified"] - a["totals"]["verified"],
            "false_done_delta": b["totals"]["false_done"] - a["totals"]["false_done"],
            "visible_minus_blind": {
                arm: reports[f"{arm}-{seed}"]["totals"]["complete"]
                - reports[f"{arm}-{seed}-blind"]["totals"]["complete"]
                for arm in ARMS
            },
        }
    wins = sum(len(r["tickets_gained"]) > len(r["tickets_lost"]) for r in result.values())
    helpful = (
        wins >= 2
        and sum(r["verified_delta"] for r in result.values()) > 0
        and sum(r["false_done_delta"] for r in result.values()) <= 0
    )
    return {"helpful": helpful, "wins": wins, "seeds": result}


def verify(root, partial=False, record=False):
    training(root, partial)
    for split in ("train", "quiz"):
        for s in sessions(split).values():
            confirm(s, ["", "UnChanged", s.ticket.probe(), *s.ticket.private()])
    names = ["base", "previous", *[f"{arm}-{seed}{mode}" for seed in SEEDS for arm in ARMS for mode in MODES]]
    found = {p.stem for p in root.glob("*.jsonl")}
    if found - set(names) or (not partial and found != set(names)):
        raise ValueError(f"Unexpected or missing traces {found.symmetric_difference(names)}")
    reports = {}
    for name in names:
        if name not in found:
            continue
        path = root / (name + ".jsonl")
        if digest(path) != path.with_suffix(".complete").read_text().strip():
            raise ValueError(f"Trace digest changed for {name}")
        result = report(path, independent=True)
        check(path.with_suffix(".json"), result, False)
        reports[name] = result
        t = result["totals"]
        sys.stdout.write(
            f"{name} verified {t['verified']}/64, complete {t['complete']}/16, false DONE {t['false_done']}, timeout {t['timeout']}\n"
        )
        sys.stdout.flush()
    if not partial:
        result = decision(reports)
        check(root / "decision.json", result, record)
        sys.stdout.write(f"Comparison helped by the frozen rule: {result['helpful']}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--partial", action="store_true")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    verify(RESULTS, args.partial, args.record)
