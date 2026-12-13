"""Verify the small-log and prompt diagnostics on CPU without model weights."""

import subprocess
import sys
from pathlib import Path


def run():
    root = Path(__file__).resolve().parent
    for module, file in [
        ("log_sweep.six.score", "log_sweep/six/report.json"),
        ("log_sweep.six.fresh.score", "log_sweep/six/fresh/results/report.json"),
        ("log_sweep.six.fresh.invariants", "log_sweep/six/fresh/results/invariants.json"),
        ("prompt_check.score", "prompt_check/results/report.json"),
        ("prompt_check.switch.score", "prompt_check/switch/results/report.json"),
        ("prompt_check.channel.score", "prompt_check/channel/results/report.json"),
        ("prompt_check.channel.score", "prompt_check/channel/extended/report.json"),
        ("prompt_check.channel.route", "prompt_check/channel/routing.json"),
        ("prompt_check.channel.confirm.score", "prompt_check/channel/confirm/results/report.json"),
        ("prompt_check.channel.confirm.sensitivity", "prompt_check/channel/confirm/results/sensitivity.json"),
    ]:
        path = root / file
        args = [] if module == "log_sweep.six.score" else [path.parent]
        if path.parent.name == "extended":
            args.append("extended")
        actual = subprocess.check_output([sys.executable, "-m", f"{__package__}.{module}", *args])
        if actual != path.read_bytes():
            raise ValueError(f"Report mismatch in {module}")
        sys.stdout.write(f"Matched {module}\n")
        sys.stdout.flush()


if __name__ == "__main__":
    run()
