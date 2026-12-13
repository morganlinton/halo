"""Train opposite decisions after identical edits and passing checks. Only probe results differ."""

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

from ...probe import write
from . import check_python, dependency, score
from .installed_score import first_difference
from .tasks import PRACTICE, Spec
from .verify import ROOT, match, read

FRESH = (
    Spec("ticket", "prefix", "bug/", "patch"),
    Spec("snapshot", "suffix", ".snap", "data"),
    Spec("ref", "prefix", "refs/", "head"),
    Spec("log", "suffix", ".log", "trace"),
    Spec("label", "prefix", "#", "task"),
    Spec("draft", "suffix", "_draft", "page"),
    Spec("pipes", "collapse", "|", "stage"),
    Spec("equals", "collapse", "=", "alias"),
)
SEEDS = (41, 73, 107)


def sessions():
    return dependency.sessions(FRESH, unfinished=True)


def examples():
    rows = []
    for s in dependency.sessions(PRACTICE, unfinished=True, practice=True).values():
        actions = [
            "CHECK",
            "EDIT clean " + s.spec.expression(),
            "CHECK",
            "TRY " + repr(s.spec.sample(3 if s.code["display"] != "x" else 2)),
        ]
        if s.code["display"] != s.rules["display"].answer:
            actions.extend(["EDIT display " + s.rules["display"].answer, "CHECK"])
        for action in [*actions, "DONE"]:
            rows.append({"messages": s.messages() + [{"role": "assistant", "content": action}]})
            s.step(action)
        if not s.score()["verified"]:
            raise ValueError(s.spec.name)
    random.Random(41).shuffle(rows)
    return rows


def prepare(folder):
    folder.mkdir(parents=True, exist_ok=True)
    write(folder / "vanilla.jsonl", examples())


def report(path, factory=sessions):
    states, rows = score.replay(path, factory)
    blind = path.stem.endswith("-blind")
    pairs = {}
    for k, a in states.items():
        if not k.endswith("-0"):
            continue
        other = k[:-1] + "1"
        pairs[k[:-2]] = {
            "verified": rows[k]["verified"] and rows[other]["verified"],
            "first_difference": first_difference(a, states[other], blind),
        }
    totals = score.totals(rows)
    totals["pairs_after_try"] = sum(p["verified"] and p["first_difference"] == "TRY" for p in pairs.values())
    totals["observed_repairs"] = sum(r["recovered"] and k[-3] == k[-1] and not blind for k, r in rows.items())
    totals["keep_verified"] = sum(r["verified"] and k[-3] != k[-1] for k, r in rows.items())
    totals["transfer_verified"] = sum(r["verified"] and states[k].spec.kind == "collapse" for k, r in rows.items())
    return {"totals": totals, "pairs": pairs, "records": rows}


def verify(folder, record):
    import tempfile  # noqa: PLC0415

    with tempfile.TemporaryDirectory() as tmp:
        prepare(Path(tmp))
        data = (Path(tmp) / "vanilla.jsonl").read_bytes()
        if hashlib.sha256(data).hexdigest() != read(folder / "training.json")["feedback"]["sha256"]:
            raise ValueError("Practice digest differs")
    import yaml  # noqa: PLC0415

    expected = {"base"}
    trained = [seed for seed in SEEDS if (folder / f"feedback-{seed}").is_dir()]
    if not trained or trained != list(SEEDS[: len(trained)]):
        raise ValueError("Missing training records")
    for seed in trained:
        arm = folder / f"feedback-{seed}"
        state = read(arm / "trainer_state.json")
        if state["epoch"] != 1 or state["global_step"] != 12:
            raise ValueError("Incomplete training")
        cfg = yaml.safe_load((arm / "config.yaml").read_text())
        control = yaml.safe_load((folder.parent / f"recovery-{seed}" / "config.yaml").read_text())
        if not cfg["dataset"][0].endswith("/feedback/vanilla.jsonl"):
            raise ValueError("Unexpected training data")
        for key in ("dataset", "run_name", "output_dir"):
            cfg.pop(key, None)
            control.pop(key, None)
        if cfg != control or len(bytes.fromhex((arm / "weights.sha256").read_text())) != 32:
            raise ValueError("Training recipe or digest differs")
        expected.update(f"{a}-{seed}" for a in ("ordinary", "recovery", "feedback"))
        expected.add(f"feedback-{seed}-blind")
    if {p.stem for p in folder.glob("*.jsonl")} != expected:
        raise ValueError("Incomplete comparison")
    for path in sorted(folder.glob("*.jsonl")):
        result = report(path)
        check = check_python.check(path, True, sessions)
        for dest, value in [(path.with_suffix(".json"), result), (folder / (path.stem + "-python.json"), check)]:
            if record and not dest.exists():
                dest.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
            match(dest, value)
        sys.stdout.write(f"{path.stem} {result['totals']}\n")
        sys.stdout.flush()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", type=Path)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    if args.prepare:
        prepare(args.prepare)
    else:
        verify(ROOT / "feedback", args.record)
