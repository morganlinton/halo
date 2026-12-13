"""Check the forecast portion of the competition manifest against replayed measurements."""

import yaml

from .audit import read
from .measurements import expand
from .offset_score import NAMES
from .tasks import ROOT


def expected():
    rows = read(ROOT / "results/summary.json")
    for suite, runs in rows.items():
        for name, counts in runs.items():
            control = name.replace("program-", "predict-") if name.startswith("program-") else "base"
            for key, value in counts.items():
                yield f"Forecast {suite} {name} vs {control} {key}", runs[control][key], value

    yield from extra()
    yield from reviews()


def reviews():
    rows = ROOT / "results"
    for group, counts in read(rows / "review.json").items():
        for key, value in counts.items():
            if key.endswith(("_wrong", "_verified")):
                yield f"Forecast independent {group} {key}", counts["original_" + key.split("_")[-1]], value
    yield from paired("independent normalized", read(rows / "review-base.json"), read(rows / "review-trained.json"))


def paired(label, control, run):
    for mode, counts in run.items():
        for key, value in counts.items():
            if type(value) is int:
                yield f"Forecast {label} {mode} {key}", control[mode][key], value


def extra():
    root = ROOT / "offset_results"
    base = read(root / "base.json")
    for name in NAMES:
        data = read(root / (name + ".json"))
        yield from paired(f"dependency {name}", base["totals"], data["totals"])
        yield from paired(f"dependency proof {name}", base["proof"]["counts"], data["proof"]["counts"])
    for group, row in read(ROOT / "results/challenge.json")["counts"].items():
        for key, value in row.items():
            if key.endswith(("_wrong", "_verified")):
                original = row["original_" + key.rsplit("_", 1)[1]]
                yield f"Forecast retrospective guard {group} {key}", original, value
    audit = read(ROOT / "results/format-audit.json")
    for mode in ("strict", "trim", "alias"):
        for condition in ("plain", "tripled"):
            k = f"{mode} {condition}"
            for metric, value in audit["program-137 " + k].items():
                yield f"Forecast retrospective {k} {metric}", audit["base " + k][metric], value
    rows = read(root / "rehearsal/summary.json")
    for suite in ("first", "scope"):
        for group in ("totals", "exact"):
            yield from paired(f"reload {suite} {group}", rows[suite + "-base"][group], rows[suite + "-adapter"][group])


def verify():
    manifest = yaml.safe_load((ROOT.parents[3] / "submission.yaml").read_text())
    points = expand(manifest["result"]["points"])
    found = [(r["label"], r["baseline"], r["value"]) for r in points if r["label"].startswith("Forecast ")]
    if sorted(found) != sorted(expected()):
        raise ValueError("Forecast manifest points differ from archived results")


if __name__ == "__main__":
    verify()
