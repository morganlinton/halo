"""Play or replay the library and command comparison with an optional stop check."""

import argparse
import json
import sys
from pathlib import Path

from .command import sessions
from .guard import guarded
from .run import policy, rollout
from .work import LIMIT


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def score(path, intervene):
    states = sessions()
    actions = rows(path)
    attempts = rows(path.with_suffix(".attempts.jsonl")) if intervene else [None] * len(actions)
    blocked = 0
    for row, attempt in zip(actions, attempts, strict=True):
        s = states[row["id"]]
        action = row["action"]
        if attempt is not None:
            stop = attempt["requested"] == "DONE" and not s.checked
            if (attempt["source"], attempt["step"], attempt["blocked"]) != (s.source(), len(s.history) + 1, stop):
                raise ValueError("Intervention record differs")
            if action != ("CHECK" if stop else attempt["requested"]):
                raise ValueError("Wrong intervention")
            blocked += int(stop)
        s.step(action)
        if row["feedback"] != s.history[-1][1]:
            raise ValueError("Feedback differs")
    if any(not s.done and len(s.history) != LIMIT for s in states.values()):
        raise ValueError("Incomplete episodes")
    results = {k: s.score() for k, s in states.items()}
    totals = {key: sum(r[key] for r in results.values()) for key in next(iter(results.values())) if key != "errors"}
    totals["both_variants"] = sum(results[f"{i}-0"]["verified"] and results[f"{i}-1"]["verified"] for i in range(6))
    totals["blocked_attempts"] = blocked
    totals["tokens"] = sum(a["tokens"] for a in actions)
    return states, {"totals": totals, "cases": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--generate", action="store_true")
    parser.add_argument("--adapter")
    parser.add_argument("--guard", action="store_true")
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    if args.adapter and not args.generate:
        parser.error("Use --generate with --adapter")
    if args.generate:
        choose = policy(args.adapter)
        if args.guard:
            with args.path.with_suffix(".attempts.jsonl").open("x") as log:
                rollout(args.path, guarded(choose, log), states=sessions())
        else:
            rollout(args.path, choose, states=sessions())
    states, result = score(args.path, args.guard)
    if args.save:
        for key, state in states.items():
            state.save(args.save / key)
    sys.stdout.write(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
