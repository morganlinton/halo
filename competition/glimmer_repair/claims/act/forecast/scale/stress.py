"""Post hoc sensitivity of the external veto. No inference or policy selection."""

import json
import sys
from collections import Counter, defaultdict
from statistics import median

from . import independent, safeguards
from .retry_review import agrees
from .world import ROOT, expression, sessions


def veto(plan, outside, votes, minimum):
    if outside is None or agrees(plan, outside):
        return False
    return sum(agrees(outside, vote) for vote in votes) >= minimum


def summarize():
    root = ROOT / "independent_results"
    first = independent.load(root, large=True)
    missing = {k: v for k, v in independent.prompts(True).items() if not first[k]}
    extended = first | independent.validate(json.loads((root / "second.json").read_text()), missing)
    lengths = [len(s.ticket.text.split()) for s in sessions("final").values()]
    midpoint = median(lengths)
    wording = defaultdict(set)
    changed = set()
    lost = set()
    diagnoses = Counter()
    rows = defaultdict(lambda: defaultdict(lambda: [0, 0, 0]))

    def observe(seed, key, t, plan, outside, votes, result):
        prompt = key.rsplit("/", 1)[0] + "/00"
        wording[t.family, t.letters, tuple(t.tools), t.direction, t.depth].add(t.text)
        filters = {
            "either": False,
            **{str(n): veto(plan, outside, votes, n) for n in range(4)},
            "retry_missing": veto(plan, extended[prompt], votes, 1),
        }
        if filters["1"] == safeguards.external_rules(plan, outside, votes)["corroborated_conflict"]:
            raise ValueError("Conflict rule changed")
        outcome = 0 if result["verified"] else 1 if result["wrong"] else 2
        if filters["1"] and outcome != 2:
            changed.add(key)
        # Consult the reference only after deciding what to withhold.
        if outcome == 0 and filters["retry_missing"] and not filters["1"]:
            lost.add(key)
            reference = expression(t.ops)
            guided_ok = agrees(plan, reference)
            outside_ok = agrees(extended[prompt], reference)
            diagnoses[f"guided_correct={guided_ok}, external_correct={outside_ok}"] += 1
        length = "short" if len(t.text.split()) <= midpoint else "long"
        for group in (
            "all",
            f"seed {seed}",
            f"family {t.family}",
            f"{seed}/{t.family}",
            length,
            f"direction {t.direction}",
        ):
            for rule, block in filters.items():
                rows[group][rule][2 if block else outcome] += 1

    controls = safeguards.writers(observe)
    for seed, control in controls.items():
        group = "all" if seed == "pooled" else f"seed {seed}"
        for rule, name in (("either", "either"), ("0", "veto_conflict"), ("1", "corroborated_conflict")):
            if rows[group][rule] != [control[name][k] for k in ("verified", "wrong", "unresolved")]:
                raise ValueError("Saved policy mismatch")
    return {
        "counts": rows,
        "retry_losses": {
            "installations": len(lost),
            "requests": len({k.rsplit("/", 1)[0] for k in lost}),
            "pairs": len({k.split("/")[0] for k in lost}),
            "diagnoses": diagnoses,
        },
        "changed_installations": sorted(changed),
        "median_words": midpoint,
        "configurations": len(wording),
        "multiple_wordings": sum(len(v) > 1 for v in wording.values()),
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), sort_keys=True) + "\n")
