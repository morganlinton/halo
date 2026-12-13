"""Retrospective filters on the existing either-vote policy using saved predictions only."""

import json
import sys
from collections import Counter, defaultdict

from . import fresh, independent
from .retry_review import agrees, approve, decide, replay, scripted
from .review import plans
from .world import ROOT, SEEDS, Episode


def external_rules(prediction, external, adapters):
    match = agrees(prediction, external)
    conflict = external is not None and not match
    return {
        "either": True,
        "veto_conflict": not conflict,
        "require_match": match,
        "corroborated_conflict": not (conflict and any(agrees(external, v) for v in adapters)),
    }


def record(totals, rules, correct, wrong, missing):
    for name, keep in rules.items():
        row = totals[name]
        row["verified"] += int(keep and correct)
        row["wrong"] += int(keep and wrong)
        row["unresolved"] += int(not keep or not (correct or wrong))
        row["accepted_without_external"] += int(missing and keep and (correct or wrong))


def check_control(rows, expected):
    row = rows["either"]
    if (row["verified"], row["wrong"], row["unresolved"]) != (
        expected["verified"],
        expected["wrong"],
        expected["withheld_or_timeout"],
    ):
        raise ValueError("Either-vote control changed")


def writers(observe=None):
    root = ROOT / "results"
    guided = plans(root / "base/guidedfinal.jsonl.gz")
    votes = {s: plans(root / f"plan1-{s}/final.jsonl.gz") for s in SEEDS}
    external = independent.load(ROOT / "independent_results", large=True)
    controls = json.loads((root / "thresholds.json").read_text())
    results = {}
    pooled = defaultdict(Counter)
    for seed in SEEDS:
        states = replay(root / f"plan1-{seed}/final.jsonl.gz", "final")
        others = [v for s, v in votes.items() if s != seed]
        totals = defaultdict(Counter)
        for key, state in states.items():
            prediction = guided[key]
            outside = external[key.rsplit("/", 1)[0] + "/00"]
            rules = external_rules(prediction, outside, [v[key] for v in votes.values()])
            # Remove one corroborator at a time, leaving the original approval vote intact.
            for omitted in SEEDS:
                remaining = [v[key] for s, v in votes.items() if s != omitted]
                rules[f"omit_{omitted}"] = external_rules(prediction, outside, remaining)["corroborated_conflict"]
            rules["exclude_writer"] = rules[f"omit_{seed}"]
            raw = Episode(state.ticket, state.working).actual
            # Only protect an existing finish if review would replace it.
            replacing = state.done and not approve(state, raw, prediction)
            own = votes[seed][key]
            protected = replacing and approve(state, raw, own) and not agrees(own, prediction)
            rules["protect_original"] = not protected
            rules["protect_and_veto"] = not protected and rules["veto_conflict"]
            rules["no_retry"] = not replacing
            # Grading is used only after computing the filters.
            result = decide({key: state}, guided, others, minimum_votes=1)["agreement"]
            if observe is not None:
                observe(seed, key, state.ticket, prediction, outside, [v[key] for v in votes.values()], result)
            record(totals, rules, result["verified"], result["wrong"], outside is None)
        check_control(totals, controls[str(seed)]["1"])
        results[str(seed)] = totals
        for name, row in totals.items():
            pooled[name].update(row)
    return {**results, "pooled": pooled}


def transfer():
    root = ROOT / "fresh_results"
    guided, second, third = [plans(root / f"{name}.jsonl.gz") for name in ("guided", "second", "third")]
    external = independent.load(root)
    selected = plans(root / "writer-partial.jsonl.gz")
    unfiltered = defaultdict(Counter)
    totals = defaultdict(Counter)
    for key, state in fresh.sessions().items():
        first = key.rsplit("/", 1)[0] + "/00"
        prediction = guided[first]
        allowed = any(agrees(prediction, v[first]) for v in (second, third))
        rules = external_rules(prediction, external[first], [selected[key], second[first], third[first]])
        outcome = scripted(state, prediction)
        record(
            unfiltered,
            rules,
            outcome is not None and outcome["verified"],
            outcome is not None and outcome["false_done"],
            external[first] is None,
        )
        if not allowed:
            outcome = None
        record(
            totals,
            rules,
            outcome is not None and outcome["verified"],
            outcome is not None and outcome["false_done"],
            external[first] is None,
        )
    check_control(totals, json.loads((ROOT / "results/veto-transfer.json").read_text())["either"])
    unfiltered["scripted"] = unfiltered.pop("either")
    check_control(
        {"either": unfiltered["scripted"]}, json.loads((ROOT / "results/veto-transfer.json").read_text())["scripted"]
    )
    return {"after_either": totals, "without_either": unfiltered}


def summarize():
    return {"writers": writers(), "scripted_transfer": transfer()}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), indent=2, sort_keys=True) + "\n")
