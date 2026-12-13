"""Retrospective approval and one scripted retry using frozen first-turn predictions."""

import gzip
import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache

from ..witness import shortest
from .challenge import review
from .control import actions
from .review import plans
from .world import ROOT, SEEDS, Episode, grade, sessions


@lru_cache(maxsize=8192)
def agrees(left, right):
    return bool(left and right and shortest((left,), right) is None)


def approve(candidate, raw, prediction):
    return (
        candidate.done
        and candidate.checked
        and review(raw, candidate.ticket.probe(), candidate.code, prediction)["challenge"]
    )


def retry(candidate, prediction):
    def step(action):
        candidate.step(action)
        return candidate.history[-1][1]

    return actions(prediction, candidate.ticket.probe(), candidate.ticket.tools, step)


def scripted(original, prediction):
    """Challenge a proposed patch against the untouched helper to avoid applying it twice."""
    candidate = Episode(original.ticket, original.working)
    if not retry(candidate, prediction) or not approve(candidate, original.actual, prediction):
        return None
    return grade(candidate)


def replay(path, split):
    states = sessions(split)
    for line in gzip.decompress(path.read_bytes()).splitlines():
        row = json.loads(line)
        state = states[row["id"]]
        state.step(row["action"])
        if state.history[-1][1] != row["feedback"]:
            raise ValueError("Replay mismatch")
    return states


def evaluate(path, split, predictions, voters, *, minimum_votes=2):
    return decide(replay(path, split), predictions, voters, minimum_votes=minimum_votes)


def decide(states, predictions, voters, *, minimum_votes=2):
    totals = defaultdict(Counter)
    pairs = defaultdict(Counter)
    for key, original in states.items():
        prediction = predictions[key]
        votes = sum(agrees(prediction, voter[key]) for voter in voters)
        helpers = Episode(original.ticket, original.working)
        accepted = approve(original, helpers.actual, prediction)
        replacement = Episode(original.ticket, original.working)
        recovered = (
            original.done
            and not accepted
            and retry(replacement, prediction)
            and approve(replacement, helpers.actual, prediction)
        )
        revised = original if accepted else replacement if recovered else None
        choices = {
            "writer": original if original.done else None,
            "review": original if accepted else None,
            "retry": revised,
            "agreement": revised if votes >= minimum_votes else None,
        }
        # Only grading sees the target. A timeout never receives another attempt.
        before = grade(original)
        after = grade(replacement) if recovered else None
        for policy, chosen in choices.items():
            counts = totals[policy]
            counts["attempts"] += 1
            if chosen is None:
                counts["withheld_or_timeout"] += 1
                continue
            outcome = after if chosen is replacement else before
            counts["verified"] += int(outcome["verified"])
            counts["wrong"] += int(outcome["false_done"])
            counts["unchecked"] += int(not outcome["verified"] and not outcome["false_done"])
            counts["wrong_to_verified"] += int(before["false_done"] and outcome["verified"])
            counts["verified_to_wrong"] += int(before["verified"] and outcome["false_done"])
            counts["retained_verified"] += int(before["verified"] and outcome["verified"])
            pairs[policy][key.split("/")[0]] += int(outcome["verified"])
    for policy, counts in totals.items():
        counts["whole_pair"] = sum(n == 8 for n in pairs[policy].values())
    return totals


def summarize(split):
    root = ROOT / "results"
    guided = plans(root / "base" / f"guided{split}.jsonl.gz")
    voters = {f"plan1-{s}": plans(root / f"plan1-{s}/{split}.jsonl.gz") for s in SEEDS}
    runs = {}
    for path in sorted(root.glob(f"*-*/{split}.jsonl.gz")):
        name = path.parent.name
        runs[name] = evaluate(path, split, guided, [v for k, v in voters.items() if k != name])
    if len(runs) != 15:
        raise ValueError("Missing writer")
    return runs


if __name__ == "__main__":
    sys.stdout.write(json.dumps({s: summarize(s) for s in ("dev", "final")}, indent=2, sort_keys=True) + "\n")
