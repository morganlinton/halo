"""Compare the same model with a runtime check before accepting an unchecked stop."""

import argparse
import json
import sys
from pathlib import Path

from .run import policy, report, rollout


def guarded(choose, log):
    def next_actions(batch):
        for state, (action, tokens) in zip(batch, choose(batch), strict=True):
            blocked = action == "DONE" and not state.checked
            log.write(
                json.dumps(
                    {"step": len(state.history) + 1, "source": state.source(), "requested": action, "blocked": blocked}
                )
                + "\n"
            )
            log.flush()
            yield ("CHECK" if blocked else action), tokens

    return next_actions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--adapter")
    args = parser.parse_args()
    with args.path.with_suffix(".attempts.jsonl").open("x") as log:
        states = rollout(args.path, guarded(policy(args.adapter), log))
    sys.stdout.write(json.dumps(report(states), indent=2) + "\n")
