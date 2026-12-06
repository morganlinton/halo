"""Transfer the disagreement rule to saved binary version plans. Never use reference labels to vote."""

import gzip
import json
import sys
from collections import Counter
from pathlib import Path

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


def summarize():
    archive = json.loads((ROOT / "test.json").read_text())["runs"]
    result = {}
    for condition in CONDITIONS:
        traces = {s: replay(s, condition) for s in SEEDS}
        result[condition] = {}
        for seed, states in traces.items():
            others = [v for s, v in traces.items() if s != seed]
            rows = {name: Counter() for name in ("writer", "disagreement")}
            for key, state in states.items():
                a, b = (v[key].plan for v in others)
                veto = state.plan is not None and a is not None and a == b and a != state.plan
                grade = state.grade()
                for name, row in rows.items():
                    keep = name == "writer" or not veto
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
