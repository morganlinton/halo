"""Experimental runner that returns a concrete counterexample instead of accepting a premature stop."""

import argparse
import json
import sys
from pathlib import Path

from .command import Command, sessions
from .parity import witness
from .run import policy, rollout
from .work import LIMIT


class Retry(Command):
    def step(self, action):
        same_output = self.rules["display"].goal == "Print the library result unchanged"
        if action == "DONE" and self.checked and not self.done and len(self.history) < LIMIT and same_output:
            mismatch = witness(self.files(), self.rules["clean"].visible[0])
            if mismatch:
                self.checked = False
                self.history.append(
                    (
                        action,
                        f"Still open. The command must match the library. Input {mismatch['input']!r} gave library {mismatch['library']!r} and command {mismatch['command']!r}. Repair and check again.",
                    )
                )
                return
        if action == "DONE" and not self.checked:
            super().step("CHECK")
            _, feedback = self.history[-1]
            self.history[-1] = (action, "Still open. Ran CHECK instead. " + feedback)
            return
        super().step(action)


def fresh():
    return {k: Retry(s.rules, s.code) for k, s in sessions().items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--adapter")
    args = parser.parse_args()
    states = rollout(args.path, policy(args.adapter), states=fresh())
    sys.stdout.write(json.dumps({k: s.score() for k, s in states.items()}, indent=2) + "\n")
