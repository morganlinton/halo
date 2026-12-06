"""Check the private brief, credit arithmetic and every numeric result point offline."""

import sys
from decimal import Decimal

import yaml

from . import historical, measurements, points
from .boundaries import archive, catalog
from .measurements import ROOT, read
from .scale import drift, fresh

ENTRY = ROOT.parents[3]


def require(text, *parts):
    for part in parts:
        if part not in text:
            raise ValueError(f"Missing or inconsistent statement {part!r}")


def row(*cells):
    return "| " + " | ".join(map(str, cells)) + " |"


def balances(ledger, note):
    table = ledger.split("| Provider | Opening USD | Posted balance USD | Decrease USD |")[1].strip().splitlines()[1:6]
    totals = [Decimal(0)] * 3
    for line, expected in zip(table, ("Modal", "Hugging Face", "Nebius", "Linkup after coupon", "Total"), strict=True):
        name, *values = [cell.strip() for cell in line.strip("|").split("|")]
        opening, remaining, spent = map(Decimal, values)
        if name != expected or opening - remaining != spent:
            raise ValueError(f"Credit arithmetic mismatch for {expected}")
        require(note, f"{name.removesuffix(' after coupon')} {spent} / {remaining}")
        if name == "Total":
            if totals != [opening, remaining, spent]:
                raise ValueError("Incorrect total credits")
        else:
            totals = [a + b for a, b in zip(totals, (opening, remaining, spent), strict=True)]


def check_brief(brief, ledger, extra):
    runs = read("scale/results/final.json")["runs"]
    totals = [0] * 4
    attempts = pairs = primary = 0
    for seed in (503, 547, 593):
        plain, plan, comparison = [runs[f"{arm}-{seed}"]["totals"] for arm in ("plain1", "plan1", "compare1")]
        values = [plain["whole_pair"], plan["whole_pair"], plain["false_done"], plan["false_done"]]
        require(ledger, row(seed, *values))
        totals = [a + b for a, b in zip(totals, values, strict=True)]
        attempts += plan["attempts"]
        pairs += plan["pairs"]
        primary += comparison["whole_pair"]
    gain = 100 * (totals[1] - totals[0]) / pairs
    wrong = totals[3] - totals[2]
    if wrong <= 0:
        raise ValueError("Revisit the safety conclusion")
    require(ledger, row("Total", *totals))
    require(
        brief,
        f"{totals[1]} versus {totals[0]} of {pairs}",
        f"{totals[3]} versus {totals[2]} across",
        f"{gain:.2f} percentage points",
        f"{wrong} more wrong",
        f"{attempts:,} installations per arm",
        f"{primary}/{pairs}",
        "failed our safety criterion",
    )
    require(extra["prediction_safety"], f"+{gain:.2f}", f"+{wrong}", f"{totals[1]}/{pairs}", f"{totals[0]}/{pairs}")
    selected = runs["plan1-503"]["totals"]
    require(
        brief,
        f"solved {selected['whole_pair']}/{selected['pairs']} held-out pairs",
        "chose seed 503 on development data",
    )
    base = runs["base"]["totals"]
    if base["timeout"] != base["attempts"]:
        raise ValueError("Original timeout count changed")
    guided = read("scale/results/final-checks.json")["base/guidedfinal"]["scripted"]
    arc = read("scale/general_results/scores.json")
    require(
        brief,
        f"solved {guided['whole_pair']} pairs",
        *(f"{a['arc']['correct']}/{a['arc']['total']}" for a in arc.values()),
    )
    failures = read("scale/results/finish-audit.json")["503"]
    if failures["verified_plan_counterexamples"] != selected["false_done"]:
        raise ValueError("A wrong finish lacks a prediction counterexample")
    require(brief, f"All {selected['false_done']} wrong finishes")
    reviews = read("scale/results/retry-review.json")["final"]
    for seed in (503, 547, 593):
        result = reviews[f"plan1-{seed}"]
        before = result["writer"]["wrong"]
        after = result["retry"]["wrong"]
        introduced = result["retry"]["verified_to_wrong"]
        if before != runs[f"plan1-{seed}"]["totals"]["false_done"]:
            raise ValueError("Mismatch between writer and replay")
        require(ledger, row(seed, before, after, after - introduced, introduced))
        if seed == 547:
            require(brief, f"seed 547, review and retry increased wrong finishes from {before} to {after}")
    original = reviews["plan1-503"]
    review = original["review"]
    require(brief, row("Guided review alone", review["verified"], review["wrong"], review["withheld_or_timeout"]))
    retry = original["retry"]
    require(brief, f"fixed {retry['wrong_to_verified']} wrong repairs but broke {retry['verified_to_wrong']} correct")
    thresholds = read("scale/results/thresholds.json")
    wrong_path = [original["writer"]["wrong"], *(thresholds["503"][str(i)]["wrong"] for i in range(3))]
    require(brief, " → ".join(map(str, wrong_path)))
    external = read("scale/independent_results/summary.json")
    policies = [original["writer"], *thresholds["503"].values(), external["retry"], external["direct"]]
    labels = (
        "Selected writer",
        "Guided review and scripted retry",
        "Require at least one of two other adapters to agree",
        "Require both to agree",
        "DeepSeek review and retry",
        "DeepSeek and script alone",
    )
    for label, counts in zip(labels, policies, strict=True):
        values = [counts[k] for k in ("verified", "wrong", "withheld_or_timeout")]
        if sum(values) != selected["attempts"]:
            raise ValueError("Incomplete policy outcomes")
        require(brief, row(label, *values))
        if label not in labels[-2:]:
            require(extra["review_counts"], "/".join(map(str, values)))
    require(
        extra["external_control"],
        f"{external['direct']['verified']}/{selected['attempts']}",
        str(external["retry"]["verified"]),
    )
    for arm, title, dose in (
        ("plain1", "Ordinary", 1),
        ("plan1", "Predict", 1),
        ("compare1", "Predict and compare", 1),
        ("plain2", "Ordinary", 2),
        ("compare2", "Predict and compare", 2),
    ):
        saved = [runs[f"{arm}-{seed}"]["totals"] for seed in (503, 547, 593)]
        require(
            ledger, row(title, dose, *(" / ".join(str(v[key]) for v in saved) for key in ("whole_pair", "false_done")))
        )
    for seed, levels in thresholds.items():
        for minimum, counts in levels.items():
            require(
                ledger,
                row(seed, minimum, *(counts[k] for k in ("verified", "wrong", "withheld_or_timeout", "whole_pair"))),
            )
    middle, strict = thresholds["503"]["1"], thresholds["503"]["2"]
    if middle["wrong"] - strict.get("wrong", 0) != 1:
        raise ValueError("Last vote no longer removes exactly one wrong finish")
    require(brief, f"{middle['verified'] - strict['verified']} more correct")
    lost = [
        sum(levels["1"].get(k, 0) - levels["2"].get(k, 0) for levels in thresholds.values())
        for k in ("wrong", "verified")
    ]
    if lost != [2, 1495]:
        raise ValueError("Update the pooled threshold interpretation")
    control = read("scale/fresh_results/control.json")
    single, agree = control["guided"], control["agreement"]
    require(
        brief,
        f"from {single['wrong']} to {agree['wrong']}",
        f"cost {single['verified'] - agree['verified']} verified finishes ({single['verified']} to {agree['verified']})",
    )
    states = fresh.replay_writer(ROOT / "scale/fresh_results/writer-partial.jsonl.gz")
    complete = sum(e.done or len(e.history) == 7 for e in states.values())
    require(brief, f"{len(states) // 8} fresh pairs", f"{complete} of {len(states)} episodes", "no full score")
    native = catalog.verify(read("boundaries/tickets.json"))
    sources = archive.verify(ROOT / "boundaries/links.json.gz")
    require(
        brief,
        f"{native['pairs']} Python version pairs",
        f"passed {native['keep'] + native['switch']} cases",
        "Glimmer has no score",
    )
    require(extra["linkup_validation"], f"{sources['searches']} searches", f"{native['apis']} APIs")
    fit = drift.summarize()
    if fit["first_displayed_difference"]["loss"]["step"] != 3:
        raise ValueError("First visible loss difference changed")
    require(brief, "step three", "Full retraining remains unverified")
    require(extra["fit_check"], f"{fit['steps']}/{fit['original_steps']}")
    balances(ledger, extra["posted_credits_usd"])


def verify():
    manifest = yaml.safe_load((ENTRY / "submission.yaml").read_text())
    rows = manifest["result"]["points"]
    repair = measurements.verify(manifest)
    points.verify()
    forecast = sum(1 for _ in points.expected())
    earlier = historical.verify(rows)
    if repair + forecast + earlier != len(rows):
        raise ValueError("Unaccounted manifest points")
    check_brief((ENTRY / "SUBMISSION.md").read_text(), (ROOT / "DECEMBER.md").read_text(), manifest["extra"])
    sys.stdout.write(
        f"Checked {len(rows)} points ({earlier} earlier, {forecast} forecast, {repair} repair), brief figures and credit arithmetic.\n"
    )


if __name__ == "__main__":
    verify()
