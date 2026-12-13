"""Check new validation wording against the historical corpus and subsequent study splits."""

import json
import sys

from ..scale.build import Index, previous, words
from ..scale.fresh import sessions
from .mine import ROOT


def check():
    index = Index()
    historical = previous(index)
    recent = set()
    for split in ("scale/train", "scale/dev", "scale/final", "sources/train", "sources/test", "recovery/test"):
        for row in json.loads((ROOT.parent / (split + ".json")).read_text()):
            recent.update(row["requests"])
    for text in recent:
        index.add(words(text))
    fresh = {state.ticket.text for state in sessions().values()}
    tickets = json.loads((ROOT / "tickets.json").read_text())
    boundaries = {text for row in tickets for text in row["requests"]}
    for text in fresh | boundaries:
        if index.near(words(text)):
            raise ValueError("Overlap with a prior request")
    return {
        "historical_strings": historical,
        "recent_requests": len(recent),
        "fresh_wordings": len(fresh),
        "boundary_wordings": len(boundaries),
        "prior_matches": 0,
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(check(), sort_keys=True) + "\n")
