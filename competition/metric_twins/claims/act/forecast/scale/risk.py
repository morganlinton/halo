"""Replay the paired safety comparison and resample whole tickets within operation families."""

import json
import math
import random
import sys
from collections import Counter, defaultdict

from .retry_review import agrees, decide, replay
from .review import plans
from .world import ROOT, SEEDS

FAMILIES = {
    7: "Prefix vs global deletion, then replace",
    8: "Suffix vs global deletion, then replace",
    9: "Double one symbol and delete another",
    10: "Delete one symbol and replace another",
    11: "Prefix vs suffix removal, then replace",
}
WRITERS = (*map(str, SEEDS), "pooled")
DRAWS = 10000
RANDOM_SEED = 673


def pair_interval(errors, n):
    """Two-sided Clopper-Pearson limits for a pair with any wrong finish, under iid pairs."""

    def solve(k, target):
        low, high = 0.0, 1.0
        for _ in range(60):
            p = (low + high) / 2
            cdf = sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))
            if cdf > target:
                low = p
            else:
                high = p
        return (low + high) / 2

    return [solve(errors - 1, 0.975) if errors else 0.0, solve(errors, 0.025) if errors < n else 1.0]


def collect():
    root = ROOT / "results"
    guided = plans(root / "base/guidedfinal.jsonl.gz")
    votes = {s: plans(root / f"plan1-{s}/final.jsonl.gz") for s in SEEDS}
    archive = json.loads((root / "opposite-check.json").read_text())["final"]
    groups = defaultdict(dict)
    families = {s: defaultdict(Counter) for s in WRITERS}
    failures = []
    for seed in SEEDS:
        states = replay(root / f"plan1-{seed}/final.jsonl.gz", "final")
        others = {s: v for s, v in votes.items() if s != seed}
        totals = Counter()
        for key, state in sorted(states.items()):
            family = state.ticket.family
            pair = key.split("/")[0]
            results = decide({key: state}, guided, list(others.values()), minimum_votes=1)
            after, before = results["agreement"], results["retry"]
            if after["unchecked"] or before["unchecked"]:
                raise ValueError("Unclassified finish")
            if after["wrong"]:
                failures.append(
                    {
                        "seed": seed,
                        "key": key,
                        "family": family,
                        "voters": [s for s, v in others.items() if agrees(guided[key], v[key])],
                    }
                )
            for writer in (str(seed), "pooled"):
                row = families[writer][str(family)]
                row["retry_verified"] += before["verified"]
                row["retry_wrong"] += before["wrong"]
                row["retry_unresolved"] += before["withheld_or_timeout"]
                row["verified"] += after["verified"]
                row["wrong"] += after["wrong"]
                row["unresolved"] += after["withheld_or_timeout"]
                row["writer_timeout"] += int(not state.done)
                row["review_unresolved"] += int(state.done and before["withheld_or_timeout"])
                row["vote_withheld"] += int(before["withheld_or_timeout"] == 0 and after["withheld_or_timeout"])
            values = groups[family].setdefault(pair, {}).setdefault(str(seed), Counter())
            for name, outcome in (("retry", before), ("either", after)):
                for field in ("verified", "wrong", "withheld_or_timeout"):
                    value = outcome[field]
                    totals[name, field] += value
                    values[name, field] += value
        for (name, field), value in totals.items():
            if archive[str(seed)][name][field] != value:
                raise ValueError("Changed policy totals")
    if set(groups) != set(FAMILIES):
        raise ValueError("Unexpected family coverage")
    return groups, families, failures


def vector(pair):
    """Four counts per writer. Pool inside a pair so repeated errors stay together."""
    rows = []
    for seed in WRITERS[:-1]:
        counts = pair[seed]
        if any(
            sum(counts[p, k] for k in ("verified", "wrong", "withheld_or_timeout")) != 8 for p in ("retry", "either")
        ):
            raise ValueError("Incomplete pair")
        rows.append(tuple(counts[p, k] for p in ("retry", "either") for k in ("wrong", "verified")))
    return sum(rows + [tuple(map(sum, zip(*rows, strict=True)))], ())


def rates(row, attempts):
    rw, rv, ew, ev = row
    return {
        "retry_all": rw / attempts,
        "either_all": ew / attempts,
        "retry_claims": rw / (rw + rv),
        "either_claims": ew / (ew + ev),
        "reduction_all": (rw - ew) / attempts,
        "reduction_claims": rw / (rw + rv) - ew / (ew + ev),
    }


def intervals(groups):
    strata = [[vector(pairs[k]) for k in sorted(pairs)] for _, pairs in sorted(groups.items())]
    rows = sum(strata, [])
    n = len(rows)

    def scores(sample):
        total = list(map(sum, zip(*sample, strict=True)))
        return {
            w: rates(total[4 * i : 4 * i + 4], 8 * n * (len(SEEDS) if w == "pooled" else 1))
            for i, w in enumerate(WRITERS)
        }

    estimates = scores(rows)
    samples = {w: defaultdict(list) for w in WRITERS}
    rng = random.Random(RANDOM_SEED)
    for _ in range(DRAWS):
        draw = [r for group in strata for r in rng.choices(group, k=len(group))]
        for w, values in scores(draw).items():
            for k, v in values.items():
                samples[w][k].append(v)
    for i, w in enumerate(WRITERS):
        for k, values in samples[w].items():
            values.sort()
            estimates[w][k + "_low"] = values[DRAWS // 40 - 1]
            estimates[w][k + "_high"] = values[DRAWS - DRAWS // 40 - 1]
        for policy, offset in (("retry", 0), ("either", 2)):
            errors = sum(r[4 * i + offset] > 0 for r in rows)
            low, high = pair_interval(errors, n)
            estimates[w].update(
                {policy + "_affected_pairs": errors, policy + "_pair_low": low, policy + "_pair_high": high}
            )
        estimates[w]["pairs"] = n
    return estimates


def summarize():
    groups, families, failures = collect()
    return {
        "draws": DRAWS,
        "seed": RANDOM_SEED,
        "intervals": intervals(groups),
        "families": families,
        "failures": failures,
    }


def band(r, key):
    return f"{100 * r[key]:.3f} [{100 * r[key + '_low']:.3f}, {100 * r[key + '_high']:.3f}]"


def tables(study):
    lines = [
        "| Writer | Denominator | Retry % | Either % | Paired reduction, percentage points |",
        "| --- | --- | --- | --- | --- |",
    ]
    for writer in WRITERS:
        r = study["intervals"][writer]
        for suffix, label in (("all", "All attempts"), ("claims", "Accepted finishes")):
            cells = [band(r, p + "_" + suffix) for p in ("retry", "either", "reduction")]
            lines.append("| " + " | ".join([writer, label, *cells]) + " |")
    lines.extend(
        [
            "",
            "#### Which operations remained unresolved?",
            "",
            "Each writer cell gives verified / wrong / unresolved after either vote. The last three columns divide pooled unresolved attempts by the first stage that stopped them. A timeout never entered retry. Review includes unsuccessful scripted retries. The vote column counts reviewed finishes that neither extra adapter supported.",
            "",
            "| Operation family | Pairs | 503 | 547 | 593 | Pooled | Timeout | Review | Vote |",
            "| --- | ---: | --- | --- | --- | --- | ---: | ---: | ---: |",
        ]
    )
    for family, label in FAMILIES.items():
        rows = [study["families"][w][str(family)] for w in WRITERS]
        fields = ("verified", "wrong", "unresolved")
        cells = ["/".join(str(r[k]) for k in fields) for r in rows]
        pooled = rows[-1]
        stops = [str(pooled[k]) for k in ("writer_timeout", "review_unresolved", "vote_withheld")]
        pairs = sum(rows[0][k] for k in fields) // 8
        lines.append("| " + " | ".join([f"{family} · {label}", str(pairs), *cells, *stops]) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), indent=2, sort_keys=True) + "\n")
