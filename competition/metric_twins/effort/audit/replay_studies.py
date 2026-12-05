"""Rebuild the diagnostic reports from saved answers. No inference or uploads."""

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from .cell.field import SHA

HERE = Path(__file__).resolve().parent
STUDIES = (
    "contracts",
    "retry_lab",
    "retry_lab.handoff",
    "binding",
    "policy_sql",
    "policy_sql.crossover",
    "policy_sql.variety",
    "policy_sql.clarify.transfer",
    "policy_sql.clarify.verifier",
)


def read(path):
    return json.loads(path.read_text())


def verify_weights():
    known = {}
    for study in (
        "contracts",
        "retry_lab",
        "binding",
        "policy_sql",
        "policy_sql/variety",
        "policy_sql/clarify/verifier",
    ):
        for seed in ("41", "42", "43"):
            root = HERE / study / "results" / seed
            for name, digest in read(root / "weights.json").items():
                label = name if name == "selected" or "-" in name else f"{name}-{seed}"
                if known.setdefault(label, digest) != digest:
                    raise ValueError(f"Changed adapter {label}")
                if name != "selected" and "-" not in name:
                    state = read(root / name / "trainer_state.json")
                    if state["epoch"] != 1 or state["global_step"] != state["max_steps"]:
                        raise ValueError(f"Incomplete training {label}")
        if study == "retry_lab" and known != read(HERE / "retry_lab/handoff/results/weights.json"):
            raise ValueError("Handoff adapter hashes differ from training jobs")
    return len(known)


def run(metr):
    with metr.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("Unexpected METR snapshot")
    sys.stdout.write(
        f"Consistent recorded hashes for {verify_weights()} adapters. These checks compare metadata only.\n"
    )
    with tempfile.TemporaryDirectory() as tmp:
        copies = subprocess.check_output([sys.executable, "-m", f"{__package__}.policy_sql.copy_ceiling"])
        if copies != (HERE / "policy_sql/copy_ceiling.json").read_bytes():
            raise ValueError("Practice expression audit mismatch")
        sys.stdout.write("Matched practice expression audit\n")
        for name in ("crossover", "variety"):
            result = subprocess.check_output([sys.executable, "-m", f"{__package__}.policy_sql.clarify.score", name])
            if result != (HERE / "policy_sql/clarify/results" / (name + ".json")).read_bytes():
                raise ValueError(f"Clarification mismatch in {name}")
            sys.stdout.write(f"Matched one-example check on {name}\n")
        jobs = [(study, "score", "report.json") for study in STUDIES]
        for study, module, expected in [*jobs, ("retry_lab", "uncapped", "uncapped.json")]:
            folder = HERE.joinpath(*study.split(".")) / "results"
            out = Path(tmp) / (study + ".json")
            inputs = [folder] if study.startswith("policy_sql.") else [folder, metr]
            with out.open("wb") as f:
                subprocess.run(
                    [sys.executable, "-m", f"{__package__}.{study}.{module}", *inputs], stdout=f, check=True
                )
            if out.read_bytes() != (folder / expected).read_bytes():
                raise ValueError(f"Replay mismatch in {study}.{module}")
            sys.stdout.write(f"Matched {study}.{module}\n")
            sys.stdout.flush()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metr", type=Path)
    run(parser.parse_args().metr)
