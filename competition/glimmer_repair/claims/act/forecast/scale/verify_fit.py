"""Run the submitted fit unchanged and stop its process group after a measured prefix."""

import argparse
import ast
import json
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

REFERENCE = Path(__file__).parent / "results/plan1-503"


def verify(out, steps, scratch):
    history = json.loads((REFERENCE / "trainer_state.json").read_text())["log_history"]
    if not 1 <= steps < len(history):
        raise ValueError("Choose a prefix shorter than the full fit")
    command = [sys.executable, "-m", __package__ + ".run", "fit", str(out), "plan", "503"]
    rows = []
    with subprocess.Popen(
        command,
        env={**os.environ, "TMPDIR": str(scratch)},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=True,
    ) as process:
        try:
            for line in process.stdout:
                if "{'loss':" not in line or "num_attended_tokens_seen" not in line:
                    continue
                metrics = ast.literal_eval(line[line.index("{'loss':") :])
                original = history[len(rows)]
                observed = {
                    k: float(metrics[k]) for k in ("loss", "grad_norm", "learning_rate", "mean_token_accuracy")
                }
                matches = all(f"{original[k]:.4g}" == f"{v:.4g}" for k, v in observed.items())
                for key in ("num_attended_tokens_seen", "num_unmasked_output_tokens_seen"):
                    observed[key] = float(metrics[key])
                    matches &= float(f"{original[key]:.4g}") == observed[key] or original[key] == observed[key]
                rows.append(dict(step=len(rows) + 1, matches=matches, **observed))
                if len(rows) == steps:
                    config = yaml.safe_load(active_config(out, scratch).read_text())
                    break
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
    if len(rows) != steps:
        raise RuntimeError(f"Training exited after {len(rows)} observed steps")
    expected = yaml.safe_load((REFERENCE / "config.yaml").read_text())
    for key in ("dataset", "output_dir"):
        del config[key], expected[key]
    fit = json.loads((out / "fit.json").read_text())
    return {
        "data_match": fit == json.loads((REFERENCE / "fit.json").read_text()),
        "config_match": config == expected,
        "steps": rows,
    }


def active_config(out, scratch):
    # The training subprocess creates the YAML beside its temporary adapter.
    candidates = [p for p in scratch.glob("tmp*/adapter.yaml") if str(out) in p.read_text()]
    if len(candidates) != 1:
        raise ValueError("Expected one active training configuration")
    return candidates[0]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--steps", type=int, default=20)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.resolve().parent) as scratch:
        report = verify(args.out.resolve(), args.steps, Path(scratch))
    sys.stdout.write(json.dumps(report) + "\n")
    if not report["data_match"] or not report["config_match"] or not all(r["matches"] for r in report["steps"]):
        raise SystemExit(1)
