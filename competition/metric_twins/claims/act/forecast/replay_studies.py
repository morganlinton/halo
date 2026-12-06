"""Recompute competition scores from action logs without a GPU or network access."""

import argparse
import json
import sys
from pathlib import Path

from ...finish import regression
from .recovery import report as recovery
from .recovery import rule
from .scale import (
    challenge,
    checks,
    coverage,
    external_report,
    external_retry,
    fallback,
    finish_audit,
    fresh,
    fresh_control,
    opposite_check,
    retry_review,
    risk,
    safeguards,
    stress,
    thresholds,
    transfer_check,
)
from .scale import report as scale
from .sources import report as sources
from .sources import veto

ROOT = Path(__file__).parent


def check(path, computed):
    expected = json.loads(path.read_text())
    if json.loads(json.dumps(computed)) != expected:
        raise ValueError(f"Replay disagrees with {path}")
    sys.stdout.write(f"Verified {path.relative_to(ROOT)}\n")


def selected():
    root = ROOT / "scale/results"
    scores = {}
    for name in ("base", "plan1-503"):
        result = scale.replay(root / name / "final.jsonl.gz", "final")
        saved = json.loads((root / "final.json").read_text())["runs"][name]
        if result["trace"] != saved["trace"] or result["totals"] != saved["totals"]:
            raise ValueError(f"Selected trace mismatch for {name}")
        scores[name] = result["totals"]
    return scores


def studies():
    root = ROOT / "scale/results"
    for split in ("dev", "final"):
        report = scale.summarize(root, split)
        check(root / f"{split}.json", report)
        totals = {name: row["totals"] for name, row in report["runs"].items()}
        if split == "dev":
            check(root / "one-pass.json", {k: v for k, v in totals.items() if "2-" not in k})
        else:
            primary = json.loads((root / "primary.json").read_text())
            if primary["primary"] != json.loads(json.dumps(report["primary"])):
                raise ValueError("Primary contrast changed")
            for name, row in primary["runs"].items():
                if totals[name] != row:
                    raise ValueError(f"Primary scores changed for {name}")
        check(root / f"{split}-checks.json", checks.summarize(root, split))
    check(root / "transfer-check.json", transfer_check.summarize())
    check(root / "retry-review.json", {s: retry_review.summarize(s) for s in ("dev", "final")})
    check(ROOT / "scale/independent_results/summary.json", external_retry.summarize())
    check(ROOT / "scale/independent_results/extended.json", external_retry.summarize(extended=True))
    check(ROOT / "scale/independent_results/fallback.json", fallback.summarize())
    check(root / "thresholds.json", thresholds.summarize())
    check(root / "safeguards.json", safeguards.summarize())
    check(root / "stress.json", stress.summarize())
    check(root / "coverage.json", coverage.summarize())
    check(root / "risk.json", risk.summarize())
    check(root / "opposite-check.json", opposite_check.summarize())
    check(root / "veto-transfer.json", opposite_check.transfer())
    check(ROOT / "sources/results/veto.json", veto.summarize())
    check(root / "fixed-voters.json", thresholds.fixed_voters())
    check(root / "finish-audit.json", finish_audit.summarize())
    prospective = ROOT / "scale/fresh_results"
    check(prospective / "control.json", fresh_control.summarize(prospective))
    check(prospective / "random.json", fresh_control.summarize(prospective, random_control=True))
    if (prospective / "summary.json").exists():
        check(prospective / "summary.json", {"teacher": fresh.verify(), "policies": fresh.score(prospective)})
    for folder in sorted((ROOT / "scale/repeats").glob("paired*")):
        saved = json.loads((folder / "summary.json").read_text())
        for arm in ("base", "trained"):
            result = scale.replay(folder / (arm + ".jsonl.gz"), "final")
            if saved[arm] != {key: result[key] for key in ("trace", "totals")}:
                raise ValueError("Paired rehearsal changed")
    for name in ("short", "long", "mixed"):
        check(ROOT / "scale/external_results" / f"{name}-challenge.json", challenge.summarize(name))
        check(ROOT / "scale/external_results" / f"{name}.json", external_report.summarize(name))
    check(ROOT / "recovery/results/rule.json", rule.summarize())
    general = ROOT / "scale/general_results"
    check(general / "scores.json", regression.report(general, ("base", "selected")))
    for study, module in (("sources", sources), ("recovery", recovery)):
        root = ROOT / study / "results"
        check(root / "test.json", module.summarize(root))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    if args.all:
        studies()
    sys.stdout.write(json.dumps(selected(), indent=2, sort_keys=True) + "\n")
