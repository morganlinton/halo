"""Secondary syntax control designed after the untrained development run exhausted its budget."""

import argparse
import json
import sys
from pathlib import Path

from ...run import decoder, load_base, rollout
from .run import save, score
from .world import Episode, sessions

GUIDE = """
Output exactly one line. A Python expression starts with x. Do not write return, Markdown or a second action.
Illustrative action syntax for unrelated characters and a dummy function:
PLAN x.replace('p', 'q')
EDIT dummy x.replace('~~p', 'p').replace('p', 'q')
PROBE
CHECK
DONE
Choose only the next action. Use the real ticket's function names and literals. A helper may already work. If a helper inserts a run of tildes before a character, undo exactly that run before applying the requested operations. Check the final probe against your independent prediction. Finish after CHECK passes.
"""


class Guided:
    def __init__(self, episode: Episode, stateful=False):
        self.stateful = stateful
        self.episode = episode

    def messages(self):
        messages = self.episode.messages()
        if self.stateful:
            history = self.episode.history
            if not history:
                hint = "Start with exactly PLAN x followed by the required method calls."
            elif self.episode.checked:
                hint = "CHECK passed. If the final probe matches the requested result for both functions, reply DONE."
            elif not self.episode.last_test:
                hint = "The current wrappers need a fresh observation. Reply PROBE."
            else:
                hint = (
                    "PLAN is no longer available. Compare each latest output to your prediction. "
                    "If both match, reply CHECK. Otherwise output EDIT followed by the first wrong "
                    "function name and a single Python expression on its helper output x. "
                    "If tildes were inserted, first remove exactly that run before the affected character. "
                    "Then apply the requested transformation."
                )
            messages[-1]["content"] = GUIDE + "\n" + messages[-1]["content"] + "\n" + hint
        else:
            messages[-1]["content"] += GUIDE
        return messages


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("split", choices=("dev", "final"))
    parser.add_argument("--weights", type=Path)
    parser.add_argument("--stateful", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    choose = decoder(*load_base(), str(args.weights) if args.weights else None)
    path = args.out / "actions.jsonl"
    rollout(
        path,
        lambda batch: choose([Guided(e, args.stateful) for e in batch]),
        states=sessions(args.split),
        batch_size=24,
    )
    result = score(path, args.split)
    save(args.out / "scores.json", result)
    sys.stdout.write(json.dumps(result["totals"]) + "\n")
