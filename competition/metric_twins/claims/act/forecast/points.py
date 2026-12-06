"""Check the forecast portion of the competition manifest against replayed measurements."""

import yaml

from .audit import read
from .tasks import ROOT


def expected():
    rows = read(ROOT / "results/summary.json")
    for suite, runs in rows.items():
        for name, counts in runs.items():
            control = name.replace("program-", "predict-") if name.startswith("program-") else "base"
            for key, value in counts.items():
                yield f"Forecast {suite} {name} vs {control} {key}", runs[control][key], value


def verify():
    manifest = yaml.safe_load((ROOT.parents[3] / "submission.yaml").read_text())
    points = manifest["result"]["points"]
    found = [(r["label"], r["baseline"], r["value"]) for r in points if r["label"].startswith("Forecast ")]
    if sorted(found) != sorted(expected()):
        raise ValueError("Forecast manifest points differ from archived results")


if __name__ == "__main__":
    verify()
