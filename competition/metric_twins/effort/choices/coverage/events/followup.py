"""Rebuild the hidden-goal study and count changes of meaning on the original study."""

import sys
import tempfile
from pathlib import Path

from ..verify import require
from . import blind
from .build import records
from .score import decide, read


def changes(pred):
    pairs = {}
    for r in records("test"):
        _, domain, view, _, field = r["id"].split("/")
        pairs.setdefault((domain, view, field), []).append(decide(r, pred, "event", 0)[1])
    require(len(pairs) == 96 and all(len(v) == 2 for v in pairs.values()), "paired inventory")
    return sum(a != b for a, b in pairs.values())


def tables(root):
    with tempfile.TemporaryDirectory() as tmp:
        require(
            blind.prepare(Path(tmp) / "probe") == Path(__file__).with_name("blind.sha256").read_text().strip(),
            "follow-up digest",
        )
    lines = [
        "# Does hiding the requested goal help?",
        "",
        "We froze eight fresh workflows at 93241f94 after inspecting the first training seed. Each condition uses the same four practice examples. Hidden omits the requested goal throughout and reuses the label for both questions. This cuts model calls from 128 to 64. Named counts labels at each use, so each hidden label counts twice. Compare within this table because the workflows and wording differ from the first experiment.",
        "",
        "| Weights | Goal | Exact /8 | Coverage /8 | False complete /16 | False missing /16 | Fields /128 | Named /128 |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    counts = []
    for name in ("base", "event-41", "event-42", "event-43"):
        counts.append(str(changes(read(root / f"{name}.jsonl"))))
        for mode, v in blind.evaluate(root / "hidden" / f"{name}.jsonl").items():
            cells = [
                name,
                mode,
                len(v["exact"]),
                len(v["decisions"]),
                v["false_complete"],
                v["false_missing"],
                v["fields"],
                v["named"],
            ]
            lines.append("| " + " | ".join(map(str, cells)) + " |")
    lines += [
        "",
        "On the original twelve workflows, the counts of changed meanings out of 96 were "
        + ", ".join(counts)
        + " in the model order above.",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.stdout.write(tables(Path(sys.argv[1])))
