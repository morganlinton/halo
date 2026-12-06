"""Replay frozen predictions. Decide approval before consulting the reference behavior."""

import gzip
import json
import sys
from collections import Counter, defaultdict

from ...work import apply
from ..witness import shortest
from .retry_review import agrees, approve
from .world import ROOT, SEEDS, Episode, expression, grade, sessions


def opposite(key):
    pair, side, installation = key.split("/")
    return f"{pair}/{1 - int(side)}/{installation}"


def distinct(plan, reverse):
    return bool(plan and reverse and not agrees(plan, reverse))


def audit(seed):
    states = sessions("final")
    path = ROOT / f"results/plan1-{seed}/final.jsonl.gz"
    for line in gzip.decompress(path.read_bytes()).splitlines():
        row = json.loads(line)
        state = states[row["id"]]
        state.step(row["action"])
        if state.history[-1][1] != row["feedback"]:
            raise ValueError("Changed feedback")
    counts = defaultdict(lambda: Counter(verified=0, wrong=0, withheld=0))
    pairs = defaultdict(Counter)
    failures = Counter()
    requests = set()
    example = None
    contradictions = 0
    for key, e in states.items():
        other = states[opposite(key)]
        different = distinct(e.plan, other.plan)
        own = approve(e, Episode(e.ticket, e.working).actual, e.plan)
        policies = {"writer": e.done, "distinct": e.done and different, "self_check": own, "both": own and different}
        outcome = grade(e)
        for name, accepted in policies.items():
            if not accepted:
                counts[name]["withheld"] += 1
            elif outcome["verified"]:
                counts[name]["verified"] += 1
                pairs[name][key.split("/")[0]] += 1
            elif outcome["false_done"]:
                counts[name]["wrong"] += 1
            else:
                raise ValueError("Unchecked finish")
        if outcome["false_done"]:
            if not e.plan:
                cause = "missing"
            elif outcome["exact_plan"]:
                cause = "correct_plan"
            elif agrees(e.plan, expression(other.ticket.ops)):
                cause = "opposite_plan"
            else:
                cause = "other_wrong_plan"
            failures[cause] += 1
            requests.add(key.rsplit("/", 1)[0])
            if e.plan and not outcome["exact_plan"]:
                witness = shortest((e.plan,), expression(e.ticket.ops))
                if witness is None or apply(e.plan, witness) == e.ticket.expected(witness):
                    raise ValueError("Prediction counterexample failed")
                contradictions += 1
                if example is None and own:
                    example = {
                        "id": key,
                        "request": e.ticket.text,
                        "plan": e.plan,
                        "input": witness,
                        "prediction": apply(e.plan, witness),
                        "required": e.ticket.expected(witness),
                        "wrappers": e.actual(witness),
                    }
    for name, row in counts.items():
        row["whole_pair"] = sum(n == 8 for n in pairs[name].values())
    if sum(failures.values()) != counts["writer"]["wrong"]:
        raise ValueError("Unclassified wrong finish")
    return {
        "policies": dict(counts),
        "wrong_by_initial_plan": failures,
        "requests_with_errors": len(requests),
        "verified_plan_counterexamples": contradictions,
        "first_self_approved_wrong_plan": example,
    }


def summarize():
    return {str(seed): audit(seed) for seed in SEEDS}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), indent=2, sort_keys=True) + "\n")
