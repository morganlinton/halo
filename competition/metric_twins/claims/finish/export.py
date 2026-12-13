"""Rebuild the seven public dataset files offline. Keep practice and evaluation separate."""

import argparse
import shutil
import tempfile
from pathlib import Path

from ..probe import write
from . import data, varied
from .confirm import panels
from .replay import verify_training


def export(out):
    out.mkdir(parents=True)
    training = out / "training"
    evaluation = out / "evaluation"
    training.mkdir()
    evaluation.mkdir()
    results = Path(__file__).parent / "results"
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        data.export(root / "initial")
        varied.export(root / "varied")
        for name in (*data.ORDERS, "varied"):
            folder = root / "varied" if name == "varied" else root / "initial" / name
            logs = results / ("field/evidence" if name == "varied" else "scope/" + name)
            source = folder / "vanilla.jsonl"
            verify_training(logs, source)
            shutil.copyfile(source, training / (name + ".jsonl"))
    for name, tasks in panels().items():
        write(evaluation / (name + ".jsonl"), tasks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    export(parser.parse_args().out)
