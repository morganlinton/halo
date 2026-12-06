"""Retrospective vetoes on the same saved retries. No reference answer enters a veto."""

import json
import sys
from collections import Counter, defaultdict

from .finish_audit import opposite
from .fresh import sessions
from .retry_review import agrees, decide, replay, scripted
from .review import plans
from .world import ROOT, SEEDS, expression


def gates(prediction, reverse, forward_votes, reverse_votes, *, match=agrees):
    support = [match(prediction, vote) for vote in forward_votes]
    conflict = [match(prediction, vote) for vote in reverse_votes]
    forward = sum(support)
    collisions = sum(conflict)
    same = match(prediction, reverse)
    reject_forward = prediction is not None and match(*forward_votes) and forward == 0
    directional = sum(
        yes and other is not None and not no for yes, other, no in zip(support, reverse_votes, conflict, strict=True)
    )
    return {
        "either_one_reverse_veto": forward >= 1 and collisions == 0,
        "positive_margin": forward > collisions,
        "directional_vote": directional >= 1,
        "two_directional_votes": directional == 2,
        "either_reverse_consensus": forward >= 1 and match(*reverse_votes) and collisions == 0,
        "retry": True,
        "either": forward >= 1,
        "forward_consensus_against_veto": not reject_forward,
        "forward_plus_one_reverse": not (reject_forward and collisions >= 1),
        "forward_plus_both_reverse": not (reject_forward and collisions == 2),
        "forward_or_one_reverse": not reject_forward and collisions == 0,
        "combined_veto": not reject_forward and collisions < 2,
        "both": forward == 2,
        "guided_collision_veto": not same,
        "one_reverse_veto": collisions == 0,
        "both_reverse_veto": collisions < 2,
        "any_reverse_veto": not same and not collisions,
        "either_guided_veto": forward >= 1 and not same,
        "either_both_reverse_veto": forward >= 1 and collisions < 2,
        "either_any_veto": forward >= 1 and not same and not collisions,
    }


def study(split, seed):
    root = ROOT / "results"
    states = replay(root / f"plan1-{seed}/{split}.jsonl.gz", split)
    guided = plans(root / f"base/guided{split}.jsonl.gz")
    voters = [plans(root / f"plan1-{s}/{split}.jsonl.gz") for s in SEEDS if s != seed]
    if any(set(v) != set(states) for v in [guided, *voters]):
        raise ValueError("Missing predictions")
    totals = defaultdict(Counter)
    pairs = defaultdict(Counter)
    caught = defaultdict(set)
    for key, state in states.items():
        other = opposite(key)
        keep = gates(guided[key], guided[other], [v[key] for v in voters], [v[other] for v in voters])
        result = decide({key: state}, guided, voters)["retry"]
        if result["unchecked"]:
            raise ValueError("Unscored finish")
        for name, accept in keep.items():
            # Only after the decision, attribute rejected errors using the opposite reference.
            if result["wrong"] and not accept:
                caught[name].add(key.rsplit("/", 1)[0])
                if agrees(guided[key], expression(states[other].ticket.ops)):
                    totals[name]["opposite_errors_caught"] += 1
            for field in ("verified", "wrong"):
                totals[name][field] += int(accept) * result[field]
            pairs[name][key.split("/")[0]] += int(accept) * result["verified"]
    for name, row in totals.items():
        row["requests_with_errors_caught"] = len(caught[name])
        row.setdefault("opposite_errors_caught", 0)
        row["withheld_or_timeout"] = len(states) - row["verified"] - row["wrong"]
        row["whole_pair"] = sum(n == 8 for n in pairs[name].values())
    fields = ("verified", "wrong", "whole_pair", "withheld_or_timeout")
    archive = json.loads((root / "retry-review.json").read_text())[split][f"plan1-{seed}"]
    for name, control in (("retry", archive["retry"]), ("both", archive["agreement"])):
        if any(control[k] != totals[name][k] for k in fields):
            raise ValueError("Matched control differs from saved replay")
    if split == "final":
        control = json.loads((root / "thresholds.json").read_text())[str(seed)]["1"]
        if any(control[k] != totals["either"][k] for k in fields):
            raise ValueError("Either-vote control differs from saved replay")
    return totals


def transfer():
    """Separate first-turn stress test. Never substitute the timed-out writer for scripted actions."""
    root = ROOT / "fresh_results"
    guided, second, third = [plans(root / f"{name}.jsonl.gz") for name in ("guided", "second", "third")]
    states = sessions()
    keys = {key for key in states if key.endswith("/00")}
    if any(set(v) != keys for v in (guided, second, third)):
        raise ValueError("Incomplete transfer predictions")
    totals = defaultdict(Counter)
    pairs = defaultdict(Counter)
    for key, original in states.items():
        first = key.rsplit("/", 1)[0] + "/00"
        other = opposite(first)
        keep = gates(guided[first], guided[other], [second[first], third[first]], [second[other], third[other]])
        outcome = scripted(original, guided[first])
        for name, accept in keep.items():
            row = totals["scripted" if name == "retry" else name]
            valid = bool(accept and outcome and outcome["verified"])
            wrong = bool(accept and outcome and outcome["false_done"])
            row["verified"] += int(valid)
            row["wrong"] += int(wrong)
            row["withheld_or_timeout"] += int(not valid and not wrong)
            pairs["scripted" if name == "retry" else name][first.split("/")[0]] += int(valid)
    for name, row in totals.items():
        row["whole_pair"] = sum(n == 8 for n in pairs[name].values())
    archive = json.loads((root / "control.json").read_text())
    for name, original in (("scripted", "guided"), ("both", "agreement")):
        expected = dict(archive[original])
        expected["withheld_or_timeout"] = expected.pop("withheld")
        if expected.pop("attempts") != len(states) or totals[name] != expected:
            raise ValueError("Transfer controls differ from archive")
    return totals


def summarize():
    return {split: {str(seed): study(split, seed) for seed in SEEDS} for split in ("dev", "final")}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transfer", action="store_true")
    sys.stdout.write(
        json.dumps(transfer() if parser.parse_args().transfer else summarize(), indent=2, sort_keys=True) + "\n"
    )
