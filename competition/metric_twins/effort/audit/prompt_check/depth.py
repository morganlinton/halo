"""Repeat the two-setting enumeration with the explicit SQL prompt."""

import json
import sys
import tempfile
from pathlib import Path

from ....generate import dump_rows
from ..log_sweep.six.fresh import depth
from .score import by_prompt


def run(folder, scratch):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, rows in by_prompt(folder)["sql"].items():
            dump_rows(root / (name + ".jsonl"), [{"id": k, "output": v} for k, v in rows.items()])
        report = json.loads((folder / "report.json").read_text())["sql"]
        (root / "report.json").write_text(json.dumps(report))
        return depth.run(root, scratch)


if __name__ == "__main__":
    sys.stdout.write(
        json.dumps(run(Path(sys.argv[1]), Path(sys.argv[2])), indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
