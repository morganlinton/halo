"""Reconstruct the December repair-study points in the submission manifest."""

import json
from pathlib import Path

ROOT = Path(__file__).parent


def read(path):
    return json.loads((ROOT / path).read_text())


def compare(label, control, run):
    for key, value in sorted(run.items()):
        if type(value) in (int, float):
            yield {"label": "Repair study " + label + " " + key, "baseline": control[key], "value": value}


def points():
    for seed, runs in read("transfer_results/comparison.json")["per_seed"].items():
        for name in ("ordinary", "varied"):
            yield from compare(f"transfer {seed} {name} vs original", runs["base"], runs[name])
    ci = read("ci/results/summary.json")["runs"]
    for name, conditions in ci.items():
        if name != "base":
            for condition, row in conditions.items():
                yield from compare(f"CI {condition} {name} vs original", ci["base"][condition], row)
    for group, split in (("scale", "dev"), ("scale", "final"), ("sources", "test")):
        path = ROOT / group / "results" / (split + ".json")
        if not path.exists():
            continue
        runs = json.loads(path.read_text())["runs"]
        for name, run in runs.items():
            if name == "base":
                continue
            if group == "scale":
                yield from compare(f"{group} {split} {name} vs original", runs["base"]["totals"], run["totals"])
            else:
                for condition, row in run.items():
                    if condition != "adapter":
                        yield from compare(
                            f"{group} {condition} {name} vs original", runs["base"][condition]["totals"], row["totals"]
                        )


if __name__ == "__main__":
    import yaml

    manifest = yaml.safe_load((ROOT.parents[3] / "submission.yaml").read_text())
    recorded = [r for r in manifest["result"]["points"] if r["label"].startswith("Repair study ")]
    if recorded != list(points()):
        raise ValueError("Repair study points disagree with saved runs")
