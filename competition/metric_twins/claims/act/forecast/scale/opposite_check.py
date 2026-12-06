"""Retrospective vetoes on the same saved retries. No reference answer enters a veto."""

import json
import sys
from collections import Counter, defaultdict

from .finish_audit import opposite
from .retry_review import agrees, decide, replay
from .review import plans
from .world import ROOT, SEEDS, expression


def gates(prediction, reverse, forward_votes, reverse_votes):
    forward = sum(agrees(prediction, vote) for vote in forward_votes)
    collisions = sum(agrees(prediction, vote) for vote in reverse_votes)
    same = agrees(prediction, reverse)
    reject_forward = agrees(*forward_votes) and forward == 0
    return {
        "retry": True,
        "either": forward >= 1,
        "forward_consensus_against_veto": not reject_forward,
        "combined_veto": not reject_forward and collisions < 2,
        "both": forward == 2,
        "guided_collision_veto": not same,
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


def summarize():
    return {split: {str(seed): study(split, seed) for seed in SEEDS} for split in ("dev", "final")}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), indent=2, sort_keys=True) + "\n")
