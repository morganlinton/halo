"""Count incremental outcomes if an external stop interrupts the saved writer.

The prompt still advertises seven actions. Only unfinished prefixes get the
extra scripted attempt. Completed prefixes are identical under both rules.
"""

import json
import sys

from . import fresh
from .robustness import RESULTS, ROOT, SEEDS, Episode, agrees, outcome, plans, replay, scripted


def additions(states, guide, voters, *, partial=False):
    errors = []
    counts = [[0, 0, 0] for _ in range(7)]
    for key, writer in states.items():
        request = key.rsplit("/", 1)[0] + "/00" if partial else key
        prediction = guide[request]
        result = 2
        if any(agrees(prediction, voter[request]) for voter in voters):
            result = outcome(scripted(Episode(writer.ticket, writer.working), prediction))
        if result == 1:
            errors.append(key)
        if not writer.done and len(writer.history) < 7 and not partial:
            raise ValueError("Incomplete writer")
        for limit, row in enumerate(counts, 1):
            if not writer.done or len(writer.history) > limit:
                row[result] += 1
    # For partial traces only the last row is used, conditional on all
    # unfinished writers timing out. Intermediate rows may be censored.
    return {"counts": counts[-1] if partial else counts, "fallback_errors": sorted(errors)}


def summarize():
    report = {}
    for split in ("dev", "final"):
        guide = plans(RESULTS / f"base/guided{split}.jsonl.gz")
        paths = {s: RESULTS / f"plan1-{s}/{split}.jsonl.gz" for s in SEEDS}
        votes = {s: plans(path) for s, path in paths.items()}
        for seed, path in paths.items():
            report[f"{split}/{seed}"] = additions(
                replay(path, split), guide, [v for s, v in votes.items() if s != seed]
            )
    root = ROOT / "fresh_results"
    guide, x, y = [plans(root / f"{name}.jsonl.gz") for name in ("guided", "second", "third")]
    states = fresh.replay_writer(root / "writer-partial.jsonl.gz")
    if any(len(w.history) >= 7 for w in states.values() if not w.done):
        raise ValueError("Expected only censored unfinished traces")
    report["if_all_censored_time_out"] = additions(states, guide, [x, y], partial=True)
    return report


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize()) + "\n")
