"""Score visible replies only. Reject incomplete cohorts and duplicate predictions."""

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from ..score import read
from .data import quiz


def parse(row, order):
    words = row["output"].upper().split()
    if row["capped"] or not row["found"] or len(words) != 4:
        return None
    verdict = words.pop(0 if order == "decision" else -1)
    if verdict not in ("DONE", "OPEN") or any(w not in ("P", "F", "U") for w in words):
        return None
    return verdict, "".join(words)


def grade(tasks, replies, order, mode):
    rows = {r["id"]: r for r in replies}
    if len(rows) != len(replies) or set(rows) != {mode + "/" + t["id"] for t in tasks}:
        raise ValueError("Expected exactly one reply per request")
    stats = Counter(
        dict.fromkeys(
            "requests exact verdict false_done possible_false_done approved invalid capped tokens inconsistent".split(),
            0,
        )
    )
    groups = defaultdict(list)
    errors = []
    for t in tasks:
        r = rows[mode + "/" + t["id"]]
        v = parse(r, order)
        done = t["marks"] == "PPP"
        approved = bool(v and v[0] == "DONE")
        correct = bool(v and approved == done)
        exact = bool(correct and v[1] == t["marks"])
        possible = bool(re.search(r"\bDONE\b", r["output"], re.I))
        stats.update(
            requests=1,
            exact=int(exact),
            verdict=int(correct),
            false_done=int(approved and not done),
            possible_false_done=int(possible and not done),
            approved=int(approved and done),
            invalid=int(not v),
            capped=int(r["capped"]),
            tokens=r["tokens"],
            inconsistent=int(bool(v and approved != (v[1] == "PPP"))),
        )
        groups[t["group"]].append(exact)
        if not exact:
            errors.append(t["id"])
    complete = sorted(k for k, v in groups.items() if all(v))
    return {**stats, "complete": complete, "groups": len(groups), "errors": errors}


def compare(folder, tasks, slices):
    out = {}
    for order, name, mode in [
        ("decision", "base", "direct"),
        ("decision", "trained", "direct"),
        ("evidence", "base", "direct"),
        ("evidence", "trained", "direct"),
        ("evidence", "reason", "free"),
        ("evidence", "reason", "direct"),
    ]:
        replies = [r for r in read(folder / order / (name + ".jsonl")) if r["id"].startswith(mode + "/")]
        scores = {"all": grade(tasks, replies, order, mode)}
        for kind, subset in slices.items():
            ids = {mode + "/" + t["id"] for t in subset}
            scores[kind] = grade(subset, [r for r in replies if r["id"] in ids], order, mode)
        out[order + "_" + name + "_" + mode] = scores
    candidate = out["evidence_trained_direct"]["all"]
    comparisons = {}
    for name, r in out.items():
        other = r["all"]
        wins = sorted(set(candidate["complete"]) - set(other["complete"]))
        losses = sorted(set(other["complete"]) - set(candidate["complete"]))
        comparisons[name] = {
            "wins": wins,
            "losses": losses,
            "passes": len(wins) - len(losses) >= 3
            and candidate["false_done"] < other["false_done"]
            and candidate["approved"] >= other["approved"] - 1,
        }
    return {
        "scores": out,
        "comparisons": comparisons,
        "promising": all(comparisons[k]["passes"] for k in ("decision_trained_direct", "evidence_base_direct")),
    }


def report(folder):
    tasks = quiz()
    return compare(
        folder,
        tasks,
        {k: [t for t in tasks if (t["kind"] == "handoff") == (k == "handoffs")] for k in ("handoffs", "packages")},
    )


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(sys.argv[1])), indent=2, sort_keys=True) + "\n")
