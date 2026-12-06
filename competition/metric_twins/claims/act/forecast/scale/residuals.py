"""Count distinct requests behind wrong finishes after the selected writer's scripted retry."""

import json
import sys
from collections import Counter

from .retry_review import agrees, decide, replay
from .review import plans
from .world import ROOT, expression


def summarize():
    root = ROOT / "results"
    states = replay(root / "plan1-503/final.jsonl.gz", "final")
    guided = plans(root / "base/guidedfinal.jsonl.gz")
    voters = [plans(root / f"plan1-{seed}/final.jsonl.gz") for seed in (547, 593)]
    requests = Counter()
    totals = Counter()
    installations = {}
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
        totals["wrong_prediction"] += not agrees(guided[key], expression(state.ticket.ops))
        totals["passed_one_vote"] += choices["agreement"]["wrong"]
    return {
        **totals,
        "pairs": len({k.split("/")[0] for k in requests}),
        "requests": len(requests),
        "requests_by_wrong_installation_count": dict(sorted(Counter(requests.values()).items())),
        "installations": dict(sorted(installations.items())),
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), indent=2) + "\n")
