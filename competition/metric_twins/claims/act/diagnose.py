"""Separate action format, repair quality and stopping. Reuse only observed action prefixes."""

import json
import sys
from collections import Counter
from pathlib import Path

from .audit import execute
from .run import replay, sessions


def diagnose(path):
    final = replay(path)
    rows = {}
    for key, s in sessions().items():
        if key.endswith("-2"):
            continue
        counts = Counter(automatic_checks=0)
        first = None
        passed_at = None
        for i, (action, feedback) in enumerate(final[key].history, 1):
            before = s.source()
            s.step(action)
            counts["actions"] += 1
            counts["invalid"] += int(feedback == "Invalid action")
            counts["multiline_invalid"] += int(feedback == "Invalid action" and "\n" in action)
            counts["checks"] += int(action == "CHECK")
            counts["unchanged_edits"] += int(feedback.startswith("Saved.") and s.source() == before)
            counts["changed_edits"] += int(s.source() != before)
            # Extra checks observe the source without changing the model's feedback.
            if s.source() != before and first is None:
                counts["automatic_checks"] += 1
                if not s.failures():
                    first = {"turn": i, "solved": not s.failures(True), "broader": not execute(s)["mismatches"]}
            if passed_at is None and not s.failures(True):
                passed_at = i
        counts["ever_correct"] = int(passed_at is not None)
        counts["auto_stopped"] = int(first is not None)
        counts["auto_correct"] = int(bool(first and first["solved"]))
        counts["auto_broader"] = int(bool(first and first["broader"]))
        rows[key] = {"counts": dict(counts), "first_visible_pass": first, "first_correct_turn": passed_at}
    totals = Counter()
    for row in rows.values():
        totals.update(row["counts"])
    return {"totals": dict(totals), "cases": rows}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(diagnose(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n")
