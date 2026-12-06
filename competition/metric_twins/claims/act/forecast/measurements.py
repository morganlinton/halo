"""Reconstruct the December repair-study points in the submission manifest."""

import json
from collections import Counter, defaultdict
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
    for folder in sorted((ROOT / "scale/repeats").glob("paired*")):
        repeat = json.loads((folder / "summary.json").read_text())
        yield from compare(
            f"same-job {folder.name} prediction vs original", repeat["base"]["totals"], repeat["trained"]["totals"]
        )
    for name in ("short", "long", "mixed"):
        path = ROOT / "scale/external_results" / (name + "-challenge.json")
        if path.exists():
            for reviewer, counts in json.loads(path.read_text()).items():
                for label in ("wrong", "correct"):
                    for policy in ("reverse", "challenge"):
                        yield {
                            "label": f"Repair study external {name} {reviewer} {policy} vs single passed {label}",
                            "baseline": counts["single_passed_" + label],
                            "value": counts[policy + "_passed_" + label],
                        }
    reviews = ROOT / "scale/results/transfer-check.json"
    if reviews.exists():
        by_agent = json.loads(reviews.read_text())
        pooled = defaultdict(lambda: defaultdict(Counter))
        for agent, reviewers in by_agent.items():
            if agent == "base":
                continue
            arm, _ = agent.split("-")
            for reviewer, counts in reviewers.items():
                pooled[arm + " pooled"][reviewer].update(counts)
        for agent, reviewers in (by_agent | pooled).items():
            for reviewer, counts in reviewers.items():
                for policy in ("single", "reverse", "challenge"):
                    for outcome in ("verified", "wrong"):
                        yield {
                            "label": f"Repair study replay {agent} {reviewer} {policy} retained {outcome}",
                            "baseline": counts.get(outcome, 0),
                            "value": counts.get(f"{policy}_passed_{outcome}", 0),
                        }
    primary = read("scale/results/primary.json")["runs"]
    for seed in (503, 547, 593):
        yield from compare(
            f"primary final {seed} comparison vs ordinary", primary[f"plain1-{seed}"], primary[f"compare1-{seed}"]
        )
    interim = ROOT / "scale/results/one-pass.json"
    if interim.exists():
        runs = json.loads(interim.read_text())
        for name, totals in runs.items():
            if name != "base":
                yield from compare(f"one pass development {name} vs original", runs["base"], totals)
    for split in ("dev", "final"):
        path = ROOT / "scale/results" / (split + "-checks.json")
        if path.exists():
            checks = json.loads(path.read_text())
            for name, row in checks.items():
                for policy in ("autonomous", "scripted"):
                    control = checks["base/" + split][policy]
                    values = row[policy]
                    keys = sorted(control.keys() | values.keys())
                    yield from compare(
                        f"prompt and controller {name} {policy} vs original",
                        {key: control.get(key, 0) for key in keys},
                        {key: values.get(key, 0) for key in keys},
                    )
    if (ROOT / "scale/general_results/scores.json").exists():
        general = read("scale/general_results/scores.json")
        for task in ("arc", "format"):
            yield from compare(
                f"general {task} selected vs original", general["base"][task], general["selected"][task]
            )
    if (ROOT / "recovery/results/test.json").exists():
        runs = read("recovery/results/test.json")["runs"]
        for seed, modes in read("recovery/results/rule.json").items():
            for mode, totals in modes.items():
                yield from compare(
                    f"outages {seed} {mode} scripted vs ordinary", runs["ordinary-" + seed]["totals"][mode], totals
                )
        for name, row in runs.items():
            if name == "base":
                continue
            yield from compare(f"outages {name} vs original", runs["base"], row)
            for mode, totals in row["totals"].items():
                yield from compare(f"outages {name} {mode} vs original", runs["base"]["totals"][mode], totals)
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
                if "hidden" in run:
                    yield from compare(
                        f"hidden {name} vs original", runs["base"]["hidden"]["totals"], run["hidden"]["totals"]
                    )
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
