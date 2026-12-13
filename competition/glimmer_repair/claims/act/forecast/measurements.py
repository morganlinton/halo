"""Reconstruct the December repair-study points in the submission manifest."""

import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

import yaml

from .scale.frontier import pool

ROOT = Path(__file__).parent


def read(path):
    return json.loads((ROOT / path).read_text())


def compare(label, control, run):
    for key, value in sorted(run.items()):
        if type(value) in (int, float):
            yield {"label": "Repair study " + label + " " + key, "baseline": control[key], "value": value}


def retry_points(label, policies):
    for name, counts in policies.items():
        if name == "writer":
            continue
        keys = sorted(set(counts) | set(policies["writer"]))
        yield from compare(
            f"{label} {name} vs writer",
            {k: policies["writer"].get(k, 0) for k in keys},
            {k: counts.get(k, 0) for k in keys},
        )


def detector_points():
    for split, writers in read("scale/results/opposite-check.json").items():
        for seed, rows in {**writers, "pooled": pool(writers)}.items():
            for name, counts in rows.items():
                if name != "retry":
                    yield from compare(f"veto {split} {seed} {name} vs retry", rows["retry"], counts)
    rows = read("scale/results/veto-transfer.json")
    for name, counts in rows.items():
        if name != "scripted":
            yield from compare(f"veto transfer {name} vs scripted", rows["scripted"], counts)
    for condition, writers in read("sources/results/veto.json").items():
        for seed, rows in writers.items():
            for name, counts in rows.items():
                if name != "writer":
                    yield from compare(f"veto version {condition} {seed} {name} vs writer", rows["writer"], counts)


def risk_points():
    study = read("scale/results/risk.json")
    for writer, rates in study["intervals"].items():
        for key, value in rates.items():
            if key.startswith("either_"):
                metric = key.removeprefix("either_")
                yield from compare(
                    f"risk {writer} either vs retry", {metric: rates["retry_" + metric]}, {metric: value}
                )
        for family, row in study["families"][writer].items():
            before = {k: row["retry_" + k] for k in ("verified", "wrong", "unresolved")}
            before.update(
                writer_timeout=row["writer_timeout"], review_unresolved=row["review_unresolved"], vote_withheld=0
            )
            yield from compare(f"risk {writer} family {family} either vs retry", before, {k: row[k] for k in before})


def safeguard_points():
    study = read("scale/results/safeguards.json")
    for group, policies in {**study["writers"], **study["scripted_transfer"]}.items():
        baseline = "scripted" if group == "without_either" else "either"
        for name, counts in policies.items():
            if name != baseline:
                yield from compare(f"external safeguard {group} {name} vs {baseline}", policies[baseline], counts)


def points():
    yield from safeguard_points()
    yield from risk_points()
    yield from detector_points()
    thresholds = read("scale/results/thresholds.json")
    for seed, voters in read("scale/results/fixed-voters.json").items():
        for voter, counts in voters.items():
            yield from compare(f"fixed voter {voter} writer {seed} vs guided retry", thresholds[seed]["0"], counts)
    for seed, rows in thresholds.items():
        for votes in ("1", "2"):
            yield from compare(f"review threshold seed {seed} minimum {votes} vs guided retry", rows["0"], rows[votes])
    for seed, audit in read("scale/results/finish-audit.json").items():
        yield from retry_points(f"finish audit seed {seed}", audit["policies"])
    history = read("scale/results/plan1-503/trainer_state.json")["log_history"]
    for row in read("scale/results/fit-prefix.json")["steps"]:
        step = row["step"]
        original = history[step - 1]
        if original["step"] != step:
            raise ValueError("Training step mismatch")
        yield from compare(
            f"partial refit step {step}", original, {k: v for k, v in row.items() if k in original and k != "step"}
        )
    for filename in ("summary", "extended"):
        policies = read(f"scale/independent_results/{filename}.json")
        direct = policies.pop("direct")
        yield from compare(f"external {filename} script alone vs writer", policies["writer"], direct)
        yield from retry_points(f"external {filename} retrospective", policies)
    fallback = read("scale/independent_results/fallback.json")
    for name, row in fallback.items():
        if name != "withhold":
            yield from compare(f"external second call {name} vs withholding", fallback["withhold"], row)
    controls = read("scale/fresh_results/control.json")
    for name, counts in controls.items():
        if name != "guided":
            yield from compare(f"fresh scripted {name} vs guided", controls["guided"], counts)
    final = read("scale/results/final.json")
    pooled = defaultdict(Counter)
    for name, row in final["runs"].items():
        pooled[name.split("-")[0]].update(row["totals"])
    for arm in ("plan1", "compare1", "compare2"):
        control = pooled["plain" + arm[-1]]
        yield from compare(f"pooled {arm} vs ordinary", control, pooled[arm])
    yield {
        "label": "Repair study prediction vs ordinary pooled whole-pair percentage",
        "baseline": 100 * pooled["plain1"]["whole_pair"] / pooled["plain1"]["pairs"],
        "value": 100 * pooled["plan1"]["whole_pair"] / pooled["plan1"]["pairs"],
    }
    for split, runs in read("scale/results/retry-review.json").items():
        for writer, policies in runs.items():
            yield from retry_points(f"retrospective {split} {writer}", policies)
    if (ROOT / "scale/fresh_results/summary.json").exists():
        yield from retry_points("fresh", read("scale/fresh_results/summary.json")["policies"])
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


# The immutable full-name index predates the publication edits. Read labels
# from it, then verify the submitted values against the original run logs.
INDEX_SHA256 = "cd86b5dd2d5945a40f67cb0f5128bb7e3668a957feffd14cdd4315bb2e32116a"


def point_id(i):
    """Three letters per row, skipping reserved YAML booleans."""
    if not 0 <= i < 14416:
        raise ValueError("Result index out of range")
    if i >= 14 * 676 + 5 * 26 + 5:  # OFF
        i += 1
    return "".join(chr(65 + i // place % 26) for place in (676, 26, 1))


@cache
def point_names():
    data = (ROOT / "comparison_names.txt").read_bytes()
    if hashlib.sha256(data).hexdigest() != INDEX_SHA256:
        raise ValueError("Comparison index changed")
    names = tuple(data.decode().splitlines())
    if len(names) != 14416 or len(set(names)) != len(names):
        raise ValueError("Invalid result index")
    return names


def expand(rows):
    """Restore names only. A missing, reordered or mislabeled row is an error."""
    result = []
    for i, (item, name) in enumerate(zip(rows, point_names(), strict=True)):
        if item["label"] != point_id(i):
            raise ValueError(f"Incorrect result ID at row {i + 1}")
        result.append(dict(item, label=name))
    return result


def verify(manifest):
    headline = manifest["result"]
    runs = read("scale/results/final.json")["runs"]
    selected = "plan1-" + str(headline["seed"])
    for field, name in (("baseline", "base"), ("value", selected)):
        if headline[field] != runs[name]["totals"]["whole_pair"]:
            raise ValueError(f"Incorrect headline {field}")
    repeats = [json.loads(p.read_text()) for p in (ROOT / "scale/repeats").glob("paired*/summary.json")]
    if len(repeats) != headline["repeats"] or not repeats:
        raise ValueError("Missing paired rehearsal")
    if math.ceil(max(r["seconds"] for r in repeats) / 60) > manifest["run"]["minutes"]:
        raise ValueError("Understated comparison duration")
    for repeat in repeats:
        for arm, name in (("base", "base"), ("trained", selected)):
            if repeat[arm] != {k: runs[name][k] for k in ("trace", "totals")}:
                raise ValueError("Rehearsal does not reproduce selected trace")
    recorded = [r for r in expand(manifest["result"]["points"]) if r["label"].startswith("Repair study ")]
    if recorded != list(points()):
        raise ValueError("Repair study points disagree with saved runs")
    sys.stdout.write(f"Verified headline, {len(repeats)} paired rehearsals and {len(recorded)} repair study points.\n")
    return len(recorded)


if __name__ == "__main__":
    verify(yaml.safe_load((ROOT.parents[3] / "submission.yaml").read_text()))
