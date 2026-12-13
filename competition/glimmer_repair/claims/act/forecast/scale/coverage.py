"""Account for every handoff and simulate sequential voting on fixed predictions."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from ...work import LIMIT
from .retry_review import agrees, approve, decide, replay, retry
from .review import plans
from .world import ROOT, SEEDS, Episode, grade


def complete(path):
    states = replay(path, "final")
    for key, state in states.items():
        if len(state.history) > LIMIT or (not state.done and len(state.history) != LIMIT):
            raise ValueError(f"Incomplete or over-budget trace {key}")
    return states


def summarize(traces=None):
    root = ROOT / "results" if traces is None else traces
    expected = json.loads((root / "thresholds.json").read_text()) if traces is None else None
    guide_path = root / "base/guidedfinal.jsonl.gz"
    complete(guide_path)
    guided = plans(guide_path)
    paths = {s: root / f"plan1-{s}/final.jsonl.gz" for s in SEEDS}
    voters = {s: plans(path) for s, path in paths.items()}
    groups = defaultdict(Counter)
    orders = defaultdict(Counter)
    recovered_pairs = set()
    for seed, path in paths.items():
        others = [v for s, v in voters.items() if s != seed]
        for key, state in complete(path).items():
            result = decide({key: state}, guided, others, minimum_votes=1)
            review, revised, accepted = (result[k] for k in ("review", "retry", "agreement"))
            votes = [agrees(guided[key], v[key]) for v in others]
            if any(r["unchecked"] for r in result.values()):
                raise ValueError("Unclassified finish")
            counts = Counter(attempts=1)
            for policy, decision in (("writer", result["writer"]), ("retry", revised)):
                for field in ("verified", "wrong", "withheld_or_timeout"):
                    counts[f"{policy}_{field}"] += decision[field]
            if accepted["withheld_or_timeout"] or not all(votes):
                counts["both_unresolved"] += 1
            else:
                counts["both_verified"] += accepted["verified"]
                counts["both_wrong"] += accepted["wrong"]
            # Matched control starts from untouched wrappers on every ticket.
            # Grade only after the challenge and both prediction votes are fixed.
            trial = Episode(state.ticket, state.working)
            raw = Episode(state.ticket, state.working).actual
            passed = retry(trial, guided[key]) and approve(trial, raw, guided[key])
            allow = passed and any(votes)
            score = grade(trial) if passed else None
            outcome = "unresolved"
            if passed:
                if not (score["verified"] or score["false_done"]):
                    raise ValueError("Unchecked script")
                outcome = "verified" if score["verified"] else "wrong"
            counts["no_votes_" + outcome] += 1
            direct = outcome if allow else "unresolved"
            counts["direct_" + direct] += 1
            counts["direct_actions"] += len(trial.history)
            counts["writer_actions"] += len(state.history)
            extended = (
                "unresolved" if accepted["withheld_or_timeout"] else "verified" if accepted["verified"] else "wrong"
            )
            if not state.done:
                counts["timeout"] += 1
                counts["extension_actions"] += len(trial.history)
                counts["extension_vote_checks"] += 2 * int(passed)
                counts["ungated_" + outcome] += 1
                counts["extension_" + direct] += 1
                extended = direct
                if direct == "verified":
                    recovered_pairs.add(key.split("/")[0])
            elif not review["withheld_or_timeout"]:
                counts["review_pass"] += 1
            else:
                if passed != bool(revised["verified"] or revised["wrong"]):
                    raise ValueError("Retry mismatch")
                counts["retry_offered"] += 1
                counts["script_actions"] += len(trial.history)
                if revised["withheld_or_timeout"]:
                    counts["retry_unresolved"] += 1
                else:
                    counts["retry_added_verified"] += revised["verified"]
                    counts["retry_added_wrong"] += revised["wrong"]
                    counts["retry_verified_after_vote"] += accepted["verified"]
                    counts["retry_wrong_after_vote"] += accepted["wrong"]
            counts["extended_" + extended] += 1
            counts["different_outcome"] += int(direct != extended)
            if not revised["withheld_or_timeout"]:
                outcome = "verified" if revised["verified"] else "wrong"
                if not any(votes):
                    counts["blocked_" + outcome] += 1
                # No caching between attempts. Ask the second voter only on a first miss.
                for name, first in zip(("lower_first", "higher_first"), votes, strict=True):
                    order = orders[name]
                    order["first_calls"] += 1
                    if not first:
                        order["second_calls"] += 1
                        if any(votes):
                            order["added_" + outcome] += 1
            for field in ("verified", "wrong", "withheld_or_timeout"):
                counts[field] += accepted[field]
            for name in ("all", f"seed {seed}", f"family {state.ticket.family}", f"installed {key.split('/')[-1]}"):
                groups[name].update(counts)
        row = groups[f"seed {seed}"]
        for field in ("verified", "wrong", "withheld_or_timeout"):
            if expected is not None and row[field] != expected[str(seed)]["1"][field]:
                raise ValueError("Either-vote total changed")
    fields = set().union(*(row.keys() for row in groups.values()))
    for row in groups.values():
        for field in fields:
            row.setdefault(field, 0)
        if (
            sum(row[k] for k in ("timeout", "retry_unresolved", "blocked_verified", "blocked_wrong"))
            != row["withheld_or_timeout"]
        ):
            raise ValueError("Handoff accounting mismatch")
    return {"groups": groups, "orders": orders, "recovered_pairs": len(recovered_pairs)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--traces", type=Path, help="Separate regenerated action archive in the layout in RERUN.md")
    sys.stdout.write(json.dumps(summarize(parser.parse_args().traces), indent=2, sort_keys=True) + "\n")
