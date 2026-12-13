"""Count distinct requests behind wrong finishes after the selected writer's scripted retry."""

import json
import sys
from collections import Counter

from .retry_review import agrees, decide, replay, retry
from .review import plans
from .world import ROOT, Episode, apply, expression


def summarize():
    root = ROOT / "results"
    states = replay(root / "plan1-503/final.jsonl.gz", "final")
    guided = plans(root / "base/guidedfinal.jsonl.gz")
    voters = [plans(root / f"plan1-{seed}/final.jsonl.gz") for seed in (547, 593)]
    requests = Counter()
    totals = Counter()
    installations = {}
    survivors = []
    for key, state in states.items():
        choices = decide({key: state}, guided, voters, minimum_votes=1)
        request, installation = key.rsplit("/", 1)
        row = installations.setdefault(installation, Counter())
        for field in ("attempts", "verified", "wrong", "withheld_or_timeout"):
            row[field] += choices["retry"][field]
        if not choices["retry"]["wrong"]:
            continue
        requests[request] += 1
        totals["wrong"] += 1
        goal = expression(state.ticket.ops)
        prediction = guided[key]
        if prediction is None:
            raise ValueError("Missing prediction on an approved retry")
        opposite = states[f"{key.split('/')[0]}/{1 - state.ticket.direction}/{installation}"]
        totals["wrong_prediction"] += not agrees(prediction, goal)
        totals["matches_opposite_request"] += agrees(prediction, expression(opposite.ticket.ops))
        probe = state.ticket.probe()
        totals["differs_on_given_probe"] += apply(prediction, probe) != state.ticket.expected(probe)
        totals["both_extra_predictions_correct"] += all(agrees(v[key], goal) for v in voters)
        if choices["agreement"]["wrong"]:
            repaired = Episode(state.ticket, state.working)
            if not retry(repaired, prediction):
                raise ValueError("Accepted retry did not replay")
            survivors.append(
                {
                    "id": key,
                    "target": goal,
                    "reviewer": prediction,
                    "other_predictions": [v[key] for v in voters],
                    "examples": [[x, state.ticket.expected(x), *repaired.actual(x)] for x in (":", "Q-", "a-")],
                }
            )
        totals["passed_one_vote"] += choices["agreement"]["wrong"]
    return {
        **totals,
        "survivors": survivors,
        "pairs": len({k.split("/")[0] for k in requests}),
        "requests": len(requests),
        "requests_by_wrong_installation_count": dict(sorted(Counter(requests.values()).items())),
        "installations": dict(sorted(installations.items())),
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), indent=2) + "\n")
