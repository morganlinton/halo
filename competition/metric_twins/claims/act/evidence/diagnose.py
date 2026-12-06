"""Separate reading a discrepancy from acting on it. This is a retrospective diagnostic."""

import json
import sys

from .verify import RESULTS
from .world import TOOLS, parse, sessions


def diagnose(path):
    states = sessions()
    first = {}
    pending = {}
    for line in path.read_text().splitlines():
        r = json.loads(line)
        k = r["id"]
        s = states[k]
        label, action = parse(r["action"])
        if k in pending:
            bits, prefix = pending.pop(k)
            first[k] = {"bits": bits, "prefix": prefix, "label": label, "action": action, "correct": False}
        elif k not in first and action == "PROBE":
            pending[k] = (s.bits(), [json.dumps(turn) for turn in s.history] + [r["action"]])
        s.step(r["action"])
        if s.history[-1][1] != r["feedback"]:
            raise ValueError("Trace differs")
        item = first.get(k)
        if item and "after" not in item:
            before = item["bits"]
            after = s.bits()
            item["after"] = after
            if before == "00":
                item["correct"] = action == "CHECK" or (action == "DONE" and s.checked)
            else:
                item["correct"] = after.count("1") < before.count("1") and all(
                    after[i] <= before[i] for i in range(len(TOOLS))
                )
    totals = {"answered_probe": len(first), "right_next_action": sum(r["correct"] for r in first.values())}
    for label, keep in [
        ("mismatch", lambda r: r["bits"] != "00"),
        ("identified_mismatch", lambda r: r["bits"] != "00" and r["label"] == r["bits"]),
        ("already_matches", lambda r: r["bits"] == "00"),
    ]:
        subset = [r for r in first.values() if keep(r)]
        totals[label] = len(subset)
        totals[label + "_acted_correctly"] = sum(r["correct"] for r in subset)
    matched = all_right = 0
    for g in {k.split("-")[0] for k in states}:
        group = [first[k] for k in first if k.startswith(g + "-")]
        if len(group) == 4 and len({tuple(r["prefix"]) for r in group}) == 1:
            matched += 1
            all_right += int(all(r["correct"] for r in group))
    totals.update(same_actions_through_probe=matched, right_next_action_on_all_four=all_right)
    return {"totals": totals, "first": first}


def report(root):
    return {p.stem: diagnose(p) for p in sorted(root.glob("*.jsonl")) if not p.stem.endswith("-blind")}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(RESULTS), indent=2, sort_keys=True) + "\n")
