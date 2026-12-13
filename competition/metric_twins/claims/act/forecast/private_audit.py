"""Check the private brief, credit arithmetic and every numeric result point offline."""

import json
import sys
from decimal import Decimal

import yaml

from . import historical, measurements, points
from .boundaries import archive, catalog
from .measurements import ROOT, read
from .scale import drift, fresh, frontier, residuals, risk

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


def check_policy_tables(ledger, original, external, errors):
    extended = read("scale/independent_results/extended.json")
    control = read("scale/fresh_results/control.json")
    for source, names in (
        (
            original,
            {
                "writer": "Original finish decision",
                "review": "Independent review",
                "retry": "Review and retry",
                "agreement": "Review, retry and agreement",
            },
        ),
        (
            external,
            {
                "writer": "Selected writer",
                "review": "External review only",
                "retry": "Review and retry",
                "agreement": "Review, retry and two agreeing adapters",
                "direct": "External prediction and script alone",
            },
        ),
        (
            extended,
            {
                "review": "Longer second call, review only",
                "retry": "Longer second call, review and retry",
                "agreement": "Longer second call, review, retry and agreement",
                "direct": "Longer second call and script alone",
            },
        ),
        (
            control,
            {
                "guided": "Guided original",
                "second": "Prediction 547",
                "third": "Prediction 593",
                "agreement": "All three agree",
                "majority": "Majority, exploratory",
                "selected_first": "Prediction 503, exploratory",
            },
        ),
    ):
        for key, label in names.items():
            counts = source[key]
            unresolved = counts["withheld" if source is control else "withheld_or_timeout"]
            require(ledger, row(label, counts["verified"], counts["wrong"], unresolved, counts["whole_pair"]))
    for key, label in {"00": "Neither", "01": "Second only", "10": "First only", "11": "Both"}.items():
        counts = errors["installations"][key]
        require(ledger, row(label, counts["verified"], counts["wrong"], counts["withheld_or_timeout"]))
    transfer = read("scale/results/transfer-check.json")
    for arm, label in {
        "plain1": "Ordinary, one pass",
        "plan1": "Prediction, one pass",
        "compare2": "Comparison, two passes",
    }.items():
        cells = []
        for reviewer, prefix in (
            ("guided_base", ""),
            ("guided_base", "single_passed_"),
            ("guided_base", "challenge_passed_"),
            ("plan503", "challenge_passed_"),
        ):
            runs = [transfer[f"{arm}-{seed}"][reviewer] for seed in (503, 547, 593)]
            cells.append(" / ".join(str(sum(r.get(prefix + k, 0) for r in runs)) for k in ("verified", "wrong")))
        require(ledger, row(label, *cells))


def check_detectors(brief, ledger, extra):
    require(ledger, frontier.table())
    study = read("scale/results/risk.json")
    require(ledger, risk.tables(study))
    reductions = {w: {k: v for k, v in r.items() if k.startswith("reduction_")} for w, r in study["intervals"].items()}
    if json.loads(extra["paired_reductions"]) != reductions:
        raise ValueError("Paired reduction intervals changed")
    r = study["intervals"]["pooled"]
    require(
        brief,
        *(
            f"{100 * r[k]:.3f}"
            for k in (
                "retry_all",
                "either_all",
                "either_claims",
                "reduction_all",
                "reduction_all_low",
                "reduction_all_high",
            )
        ),
    )
    require(
        ledger,
        f"{100 * r['either_pair_low']:.3f}%–{100 * r['either_pair_high']:.3f}%",
        f"{100 * study['intervals']['547']['either_pair_high']:.3f}%",
    )
    rows = list(study["families"]["pooled"].values())
    totals = {k: sum(row[k] for row in rows) for k in rows[0]}
    require(
        brief,
        f"{totals['verified']:,} verified, {totals['wrong']} wrong and {totals['unresolved']} unresolved",
        f"withheld {totals['retry_wrong'] - totals['wrong']} wrong and {totals['retry_verified'] - totals['verified']} correct",
    )
    require(
        ledger,
        f"{totals['writer_timeout']} timed out, {totals['review_unresolved']} stopped at review and {totals['vote_withheld']} lacked an extra vote",
    )
    writers = read("scale/results/opposite-check.json")["final"]
    for seed, policies in writers.items():
        names = ("retry", "both_reverse_veto", "forward_consensus_against_veto", "combined_veto", "either")
        require(ledger, row(seed, *(f"{policies[k]['verified']} / {policies[k]['wrong']}" for k in names)))
    transfer = read("scale/results/veto-transfer.json")
    versions = read("sources/results/veto.json")["normal"]

    def counts(r, last="withheld_or_timeout"):
        return f"{r['verified']}/{r['wrong']}/{r[last]}"

    for policy, label in (
        ("retry", "No filter"),
        ("forward_consensus_against_veto", "Both agree against the proposed behavior"),
        ("one_reverse_veto", "Withhold on one or more reverse matches"),
        ("both_reverse_veto", "Withhold on two reverse matches"),
        ("forward_or_one_reverse", "Withhold on disagreement or one reverse match"),
        ("either", "Require either forward vote"),
        ("both", "Require both forward votes"),
    ):
        values = [counts(writers[str(seed)][policy]) for seed in (503, 547, 593)]
        require(ledger, row(label, *values))
        if policy in ("forward_consensus_against_veto", "one_reverse_veto"):
            require(extra["detector_scope"], ", ".join(values))
    for policy in ("scripted", "forward_consensus_against_veto", "one_reverse_veto", "either", "both"):
        require(ledger, counts(transfer[policy]))
    for seed, votes in versions.items():
        before, after = votes["writer"], votes["disagreement"]
        if before["unchecked"] != after["unchecked"]:
            raise ValueError("Version table needs separate unchecked counts")
        require(ledger, row(seed, counts(before, "unresolved"), counts(after, "unresolved"), before["unchecked"]))
    for policy, label in (
        ("writer", "Writer"),
        ("one_reverse_veto", "Reverse"),
        ("forward_or_one_reverse", "Reverse + disagreement"),
        ("either", "Either"),
        ("either_one_reverse_veto", "Reverse + either"),
        ("both", "Both"),
    ):
        values = [versions[seed][policy] for seed in ("607", "613", "619")]
        if [v["unchecked"] for v in values] != [0, 0, 2]:
            raise ValueError("Changed unchecked version counts")
        require(ledger, row(label, *(counts(v, "unresolved") for v in values)))
    pooled = frontier.pool(writers)
    for name in ("retry", "one_reverse_veto", "forward_or_one_reverse", "either", "both"):
        require(extra["combined_scope"], counts(pooled[name]))
    selected = writers["503"]["forward_consensus_against_veto"]
    require(
        brief,
        f"{selected['verified']:,} verified, {selected['wrong']} wrong and {selected['withheld_or_timeout']} unresolved",
    )


def check_brief(brief, ledger, extra):
    # Keep the primary result and limitations in the brief. The linked results
    # log carries the individual writer table and secondary controls.
    require(
        brief,
        "COVERAGE.md",
        "443 → 39 → 1 → 0",
        "failed my safety criterion",
        "384 additional wrong finishes",
        "40/179 held-out pairs",
        "13.97 percentage points",
        "Full retraining remains unverified",
        "step three",
    )
    counts = read("scale/results/coverage.json")["groups"]["all"]
    for policy, fields in (
        ("Review and retry", ("retry_verified", "retry_wrong", "retry_withheld_or_timeout")),
        ("Either extra vote", ("verified", "wrong", "withheld_or_timeout")),
        ("Both votes", ("both_verified", "both_wrong", "both_unresolved")),
    ):
        require(brief, row(policy, *(counts[k] for k in fields)))
    brief = brief + "\n" + (ROOT / "COVERAGE.md").read_text()
    check_detectors(brief, ledger, extra)
    guards = read("scale/results/safeguards.json")["writers"]
    for policy, label in (
        ("either", "Either vote"),
        ("protect_original", "Protect a self-consistent original"),
        ("veto_conflict", "Veto any external conflict"),
        ("require_match", "Require external agreement"),
        ("corroborated_conflict", "Veto only corroborated external conflict"),
    ):
        cells = [
            "/".join(str(guards[w][policy][k]) for k in ("verified", "wrong", "unresolved")) for w in risk.WRITERS
        ]
        require(ledger, row(label, *cells))
    require(brief, "both catches depended on adapter 593 and one installation")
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
    article = (ENTRY / "space/index.html").read_text()
    for label, arm, passes in (
        ("Ordinary", "plain", 1),
        ("Predict", "plan", 1),
        ("Predict and compare", "compare", 1),
        ("Ordinary", "plain", 2),
        ("Predict and compare", "compare", 2),
    ):
        scores = [runs[f"{arm}{passes}-{seed}"]["totals"] for seed in (503, 547, 593)]
        require(
            ledger,
            row(label, passes, *(" / ".join(str(score[k]) for score in scores) for k in ("whole_pair", "false_done"))),
        )
    primary_wrong = sum(runs[f"compare1-{seed}"]["totals"]["false_done"] for seed in (503, 547, 593))
    require(
        article,
        f"{totals[1]}/{pairs} pair attempts versus {totals[0]}/{pairs}",
        f"from {totals[2]} to {totals[3]} in {attempts:,}",
        f"{primary}/{pairs} and made {primary_wrong:,} wrong finishes",
    )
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
    for writer, voters in read("scale/results/fixed-voters.json").items():
        if set(voters) != {"503", "547", "593"} - {writer}:
            raise ValueError("Incomplete fixed-voter comparison")
        for voter, counts in voters.items():
            require(
                ledger,
                row(writer, voter, *(counts[k] for k in ("verified", "wrong", "withheld_or_timeout", "whole_pair"))),
            )
    original = reviews["plan1-503"]
    review = original["review"]
    require(brief, row("Guided review alone", review["verified"], review["wrong"], review["withheld_or_timeout"]))
    retry = original["retry"]
    require(brief, f"fixed {retry['wrong_to_verified']} wrong repairs but broke {retry['verified_to_wrong']} correct")
    thresholds = read("scale/results/thresholds.json")
    wrong_path = [original["writer"]["wrong"], *(thresholds["503"][str(i)]["wrong"] for i in range(3))]
    require(brief, " → ".join(map(str, wrong_path)))
    require(article, " → ".join(map(str, wrong_path)))
    errors = residuals.summarize()
    require(
        article,
        f"In {errors['matches_opposite_request']} it predicted exactly what the opposite request asked for",
        f"In {errors['differs_on_given_probe']}, knowing the correct output",
    )
    for given, expected, left, right in errors["survivors"][0]["examples"]:
        if left != right:
            raise ValueError("Demo wrappers now disagree")
        require(
            article,
            f"Input <code>{given}</code></summary>Expected <code>{expected}</code>. Both returned <code>{left}</code>",
        )
    fallback = read("scale/independent_results/fallback.json")["plan1-547"]
    if fallback["wrong"] != 0:
        raise ValueError("Second-call sensitivity result changed")
    for document in (brief, article):
        require(document, f"verified {fallback['verified']:,} finishes with zero wrong")
    require(article, f"{fallback['withheld_or_timeout']} unresolved")
    external = read("scale/independent_results/summary.json")
    check_policy_tables(ledger, original, external, errors)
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
    sizes = read("scale/solvable.json")
    total = sum(x["pairs"] for x in sizes.values())
    verified = sum(x["verified_installations"] for x in sizes.values())
    proposed = read("scale/selection.json")["proposed_pairs"]
    training = read("scale/results/plan1-503/fit.json")
    require(
        article,
        f"{total} pairs from {proposed}",
        f"{verified:,} installations",
        f"{sizes['train']['pairs']} practice, {sizes['dev']['pairs']} development and {sizes['final']['pairs']} held-out",
        f"{training['rows']:,} action examples",
        f"{complete} of {len(states)} episodes",
        f"from {single['verified']} to {agree['verified']}",
        f"{fit['steps']} of {fit['original_steps']} steps",
    )
    balances(ledger, extra["posted_credits_usd"])
    for provider in ("Modal", "Hugging Face", "Nebius", "Linkup"):
        spent = extra["posted_credits_usd"].split(provider + " ")[1].split(" /")[0]
        require(article, f"${spent} on {provider}")


def check_packet(packet, brief, extra):
    writers = read("scale/results/opposite-check.json")["final"]
    pooled = frontier.pool(writers)
    retry, either, both = (pooled[k] for k in ("retry", "either", "both"))
    for label, counts in (("Review and retry", retry), ("Require either extra vote", either), ("Require both", both)):
        require(packet, row(label, counts["verified"], counts["wrong"], counts["withheld_or_timeout"]))
    accepted = either["verified"] + either["wrong"]
    study = read("scale/results/risk.json")
    rates = study["intervals"]["pooled"]
    failures = study["failures"]
    if len(failures) != either["wrong"] or len({f["key"] for f in failures}) != 1:
        raise ValueError("Shared failure changed")
    for doc in (packet, brief):
        require(
            doc,
            f"{accepted:,} accepted finishes",
            f"{rates['pairs']} pairs",
            f"withheld {retry['wrong'] - either['wrong']} wrong and {retry['verified'] - either['verified']} correct",
            f"{100 * rates['retry_all']:.3f}%",
            f"{100 * rates['either_all']:.3f}%",
            f"{100 * rates['reduction_all']:.3f} percentage points",
            f"{100 * rates['reduction_all_low']:.3f}–{100 * rates['reduction_all_high']:.3f}",
            "Writer 503 was already wrong. Scripted retry replaced writer 593’s correct repair.",
            "384 additional wrong finishes",
            "40/179",
            "Full retraining remains unverified",
        )
    require(
        packet,
        f"{sum(either[k] for k in frontier.FIELDS):,} attempts",
        f"{either['verified'] - both['verified']:,} correct finishes",
        "December 13, 2026, 11:59 PM Pacific",
    )
    require(extra["safety_scope"], "Voter 547 supported the reversed substitution", "writer 593’s correct repair")


def verify():
    manifest = yaml.safe_load((ENTRY / "submission.yaml").read_text())
    rows = measurements.expand(manifest["result"]["points"])
    repair = measurements.verify(manifest)
    points.verify()
    forecast = sum(1 for _ in points.expected())
    earlier = historical.verify(rows)
    if repair + forecast + earlier != len(rows):
        raise ValueError("Unaccounted manifest points")
    ledger = (ROOT / "DECEMBER.md").read_text()
    require(ledger.split("## One-pass", 1)[0], f"The current manifest has {len(rows):,} checked points.")
    require(ledger, f"{repair:,} repair points")
    brief = (ENTRY / "SUBMISSION.md").read_text()
    check_brief(brief, ledger, manifest["extra"])
    check_packet((ENTRY / "MORGAN_REVIEW.md").read_text(), brief, manifest["extra"])
    sys.stdout.write(
        f"Checked {len(rows)} points ({earlier} earlier, {forecast} forecast, {repair} repair), brief figures and credit arithmetic.\n"
    )


if __name__ == "__main__":
    verify()
