"""Rebuild the private evidence study and check archived predictions without loading model weights."""

import hashlib
import json
import tempfile
from pathlib import Path

from .build import build
from .score import report
from .transfer import compare, prepare

HERE = Path(__file__).parent


def check():
    results = HERE / "results"
    original = results / "original"
    transfer = results / "transfer"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        if build(work / "inputs") != json.loads((HERE / "frozen.json").read_text()):
            raise ValueError("Changed training or evaluation inputs")
        path = work / "transfer.jsonl"
        prepare(path)
        if hashlib.sha256(path.read_bytes()).hexdigest() != (HERE / "combined.sha256").read_text().strip():
            raise ValueError("Changed transfer prompts")
    if report(original) != json.loads((original / "scores.json").read_text()):
        raise ValueError("Original scores differ")
    if compare(original, transfer) != json.loads((transfer / "scores.json").read_text()):
        raise ValueError("Transfer scores differ")
    for arm in ("ordinary", "paired", "shuffled"):
        for seed in (41, 42, 43):
            folder = original / f"{arm}-{seed}"
            state = json.loads((folder / "trainer_state.json").read_text())
            tokens = state["log_history"][-1]["num_attended_tokens_seen"]
            if state["global_step"] != 8 or tokens != (37355 if arm == "ordinary" else 34547):
                raise ValueError(f"Unexpected training budget in {folder}")
            if len(bytes.fromhex((folder / "adapter.sha256").read_text().split()[0])) != 32:
                raise ValueError("Invalid digest")


if __name__ == "__main__":
    check()
