"""Stress the frozen vote and two post hoc timeout rules on saved final traces.

Rows count verified, wrong, unresolved and whole pairs. Each whole pair needs
eight verified outcomes for one writer. Other arms reuse tickets and voters.
"""

import gzip
import json
import sys
from collections import Counter, defaultdict

from . import fresh
from .retry_review import agrees, approve, replay, scripted
from .review import plans
from .world import ROOT, SEEDS, Episode, grade

RESULTS = ROOT / "results"
POLICIES = ("writer", "retry", "either", "recover", "strict")


def outcome(score):
    if score is None:
        return 2
    if score["verified"] == score["false_done"]:
        raise ValueError("Unclassified finish")
    return int(score["false_done"])


def score(writer, plan, n):
    raw = Episode(writer.ticket, writer.working)
    keep = approve(writer, raw.actual, plan)
    # All thresholds use only observable review and vote decisions.
    original = outcome(grade(writer)) if writer.done else 2
    revised = original if keep else outcome(scripted(raw, plan))
    retry = revised if writer.done else 2
    return (
        original,
        retry,
        retry if n else 2,
        revised if n else 2,
        revised if n >= (1 if keep else 2) else 2,
    )


def transfer(limit):
    """Artificial shorter budget only. Never count censored traces as seven-action timeouts."""
    root = ROOT / "fresh_results"
    reviewers = [plans(root / f"{name}.jsonl.gz") for name in ("guided", "second", "third")]
    states = fresh.sessions()
    for line in gzip.decompress((root / "writer-partial.jsonl.gz").read_bytes()).splitlines():
        row = json.loads(line)
        state = states[row["id"]]
        if len(state.history) < limit:
            state.step(row["action"])
            if state.history[-1][1] != row["feedback"]:
                raise ValueError("Feedback mismatch")
    totals = [Counter() for _ in POLICIES]
    for key, state in states.items():
        if not state.done and len(state.history) != limit:
            raise ValueError("Incomplete transfer budget")
        first = key.rsplit("/", 1)[0] + "/00"
        plan, x, y = [v[first] for v in reviewers]
        votes = sum(agrees(plan, v) for v in (x, y))
        for row, value in zip(totals, score(state, plan, votes), strict=True):
            row[value] += 1
    return {name: [r[i] for i in range(3)] for name, r in zip(POLICIES, totals, strict=True)}


def summarize():
    guided = plans(RESULTS / "base/guidedfinal.jsonl.gz")
    votes = {s: plans(RESULTS / f"plan1-{s}/final.jsonl.gz") for s in SEEDS}
    failures = json.loads((RESULTS / "risk.json").read_text())["failures"]
    excluded = {r["key"].split("/")[0] for r in failures}
    rows = defaultdict(lambda: {p: Counter() for p in POLICIES})
    errors = defaultdict(set)
    for arm in ("plan1", "plain1", "plain2", "compare1", "compare2"):
        for seed in SEEDS:
            states = replay(RESULTS / f"{arm}-{seed}/final.jsonl.gz", "final")
            pairs = defaultdict(list)
            for key, writer in states.items():
                plan = guided[key]
                n = sum(agrees(plan, v[key]) for s, v in votes.items() if s != seed)
                decisions = score(writer, plan, n)
                pair = key.split("/")[0]
                pairs[writer.ticket.family, pair].append(decisions)
                for policy, result in zip(POLICIES, decisions, strict=True):
                    if result == 1:
                        errors[arm, policy].add(pair)
            for (family, pair), attempts in pairs.items():
                if len(attempts) != 8:
                    raise ValueError("Incomplete pair")
                groups = [arm, f"{arm}/{seed}"]
                if pair not in excluded:
                    groups.append(f"{arm}/without_failed_pair")
                if arm == "plan1":
                    groups.extend(f"omit_family_{f}" for f in {x[0] for x in pairs} if f != family)
                for policy, scores in zip(POLICIES, zip(*attempts, strict=True), strict=True):
                    for group in groups:
                        row = rows[group][policy]
                        row.update(scores)
                        row[3] += int(all(x == 0 for x in scores))
    return {
        "short_transfer": {str(n): transfer(n) for n in (3, 4)},
        "counts": {g: {p: [r[i] for i in range(4)] for p, r in policies.items()} for g, policies in rows.items()},
        "wrong_pairs": {
            f"{a}/{p}": sorted(keys) for (a, p), keys in errors.items() if p in ("either", "recover", "strict")
        },
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), sort_keys=True) + "\n")
