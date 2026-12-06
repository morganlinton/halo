"""Generate per-checkpoint results from replayed traces, retaining both scoring rules."""

import argparse
import json
import sys
from pathlib import Path

from .audit import read
from .certify import folders
from .tasks import ROOT


def results(root):
    proof = read(root / "certificates.json")
    rows = {}
    for folder in folders(root):
        for p in sorted(folder.glob("*.jsonl")):
            report = read(p.with_suffix(".json"))
            cert = proof[p.stem]
            for suite, totals in report["totals"].items():
                run = p.stem.removeprefix("scope-")
                values = {**totals, **report.get("scope", {}).get(suite, {}), **cert["counts"][suite]}
                records = {k.split("/")[1]: r for k, r in report["records"].items() if k.startswith(suite + "/")}
                good = {k for k, r in records.items() if r["verified"] and suite + "/" + k not in cert["exceptions"]}
                groups = {k.split("-")[0] for k in records}
                values["exact_complete"] = sum(
                    all(g + "-" + ab in good for ab in ("00", "01", "10", "11")) for g in groups
                )
                if suite in ("simple", "revealing", "reverse", "blind"):
                    values["exact_both_targeted"] = sum(
                        all(k in good and records[k]["targeted"] for k in (f"{2 * i:02}-{ab}", f"{2 * i + 1:02}-{ab}"))
                        for i in range(len(groups) // 2)
                        for ab in ("00", "01", "10", "11")
                    )
                rows.setdefault(suite, {})[run] = values
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT / "results")
    sys.stdout.write(json.dumps(results(parser.parse_args().root), sort_keys=True, indent=2) + "\n")
