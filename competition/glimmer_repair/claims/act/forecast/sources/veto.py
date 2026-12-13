"""Transfer the disagreement rule to saved binary version plans. Never use reference labels to vote."""

import gzip
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from ..scale.finish_audit import opposite
from ..scale.opposite_check import gates
from .run import CONDITIONS, SEEDS
from .world import sessions

ROOT = Path(__file__).parent / "results"


def replay(seed, condition):
    states = sessions("test", condition)
    with gzip.open(ROOT / f"predict-{seed}/{condition}.jsonl.gz", "rt") as stream:
        for line in stream:
            item = json.loads(line)
            episode = states[item["id"]]
            episode.step(item["action"])
            if episode.history[-1][1] != item["feedback"]:
                raise ValueError("Changed version feedback")
    return states


def match(left, right):
    return left is not None and left == right


def summarize():
    archive = json.loads((ROOT / "test.json").read_text())["runs"]
    result = {}
    for condition in CONDITIONS:
        traces = {s: replay(s, condition) for s in SEEDS}
        result[condition] = {}
        for seed, states in traces.items():
            others = [v for s, v in traces.items() if s != seed]
            rows = defaultdict(Counter)
            for key, state in states.items():
                other = opposite(key)
                decisions = gates(
                    state.plan,
                    states[other].plan,
                    [v[key].plan for v in others],
                    [v[other].plan for v in others],
                    match=match,
                )
                grade = state.grade()
                for name, keep in decisions.items():
                    label = {"retry": "writer", "forward_consensus_against_veto": "disagreement"}.get(name, name)
                    row = rows[label]
                    row["verified"] += int(keep and grade["verified"])
                    row["wrong"] += int(keep and grade["false_done"])
                    row["documented"] += int(keep and grade["documented"])
                    row["unchecked"] += int(keep and state.done and not (grade["verified"] or grade["false_done"]))
                    row["unresolved"] += int(not keep or not state.done)
            original = archive[f"predict-{seed}"][condition]["totals"]
            for field in ("verified", "documented", "wrong"):
                if rows["writer"][field] != original["false_done" if field == "wrong" else field]:
                    raise ValueError("Version control changed")
            result[condition][str(seed)] = rows
    return result


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), indent=2, sort_keys=True) + "\n")
