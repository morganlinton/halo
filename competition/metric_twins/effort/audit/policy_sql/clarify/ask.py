"""Print one diagnostic example, or use a supplied value to filter candidate short SQL."""

import argparse
import json
import sys
from pathlib import Path

from .probe import choose, retain, signatures, winner


def ask(question, candidates, value):
    cases, votes = signatures(question, candidates)
    index = choose(votes)
    if index is None:
        return {"status": "no usable candidates"}
    result = {
        "question": question,
        "attempts_as_pass_then_tokens": dict(
            zip(("opening", "same_agent_backup", "other_agent_backup"), cases[index], strict=True)
        ),
        "usable": len(votes),
    }
    if value is None:
        return {
            **result,
            "status": "What number should this single example contribute before averaging? Use 1 or 0 for an event.",
        }
    kept = retain(votes, index, value)
    pick = winner(kept, candidates)
    return {
        **result,
        "remaining": len(kept),
        "status": "inspect candidate" if pick else "none match",
        "candidate": candidates[pick] if pick else None,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--value", type=float)
    args = parser.parse_args()
    data = json.loads(args.input.read_text())
    sys.stdout.write(json.dumps(ask(data["question"], data["candidates"], args.value), indent=2) + "\n")
