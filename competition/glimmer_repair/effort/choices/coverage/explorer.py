"""Portable record viewer with exact archived predictions. No network or live inference."""

import argparse
import json
from pathlib import Path

from . import ledger
from .build import corpus, truth
from .score import interpret, read, score
from .switch import records


def study(root, rows):
    models = {}
    cases = {}
    for row in rows:
        key, side, view = map(int, row["id"].split("/"))
        valid, gaps = truth(row)
        cases.setdefault(key, {})[f"{side}-{view}"] = {**row, "valid": sorted(valid), "gaps": sorted(gaps)}
    for f in sorted(root.glob("*.jsonl")):
        arm = f.stem.removeprefix("base-").split("-")[0]
        outputs = read(f)
        summary = score(arm, outputs, rows)
        predictions = {}
        for row in rows:
            raw = outputs[row["id"]]
            label, gaps, chosen = interpret(arm, raw, row["roster"], {k: v["ids"] for k, v in row["feeds"].items()})
            predictions[row["id"]] = [
                raw,
                label,
                sorted(gaps) if gaps is not None else None,
                sorted(chosen) if chosen is not None else None,
            ]
        models[f.stem] = {
            "predictions": predictions,
            "passed": summary["pairs"]["decision"]["passed"],
            "falseComplete": summary["questions"]["false_complete"],
            "invalid": summary["questions"]["invalid"],
            "exact": summary["pairs"].get("exact_sources", {}).get("count"),
        }
    return {"cases": [cases[k] for k in sorted(cases)], "models": models}


def render(root):
    payload = [
        study(root / "primary", corpus(True)),
        study(root / "switch", records()),
        study(root / "examples", corpus(True)),
        study(root / "switch-examples", records()),
        study(root / "ledger", ledger.records()),
        study(root / "ledger-examples", ledger.records()),
    ]
    return (
        Path(__file__)
        .with_name("viewer.html")
        .read_text()
        .replace("/*DATA*/null", json.dumps(payload).replace("<", r"\u003c"))
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    a.output.write_text(render(a.root))
