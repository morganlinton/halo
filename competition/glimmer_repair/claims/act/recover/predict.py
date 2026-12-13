"""Use identical budgets and tools for every model."""

import argparse
from pathlib import Path

from ..run import policy, rollout
from .tasks import sessions

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--adapter")
    parser.add_argument("--blind", action="store_true")
    args = parser.parse_args()
    states = sessions()
    for s in states.values():
        s.blind = args.blind
    rollout(args.out, policy(args.adapter), states=states)
