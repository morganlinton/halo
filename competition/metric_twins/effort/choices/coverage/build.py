"""Synthetic record coverage. Gold comes from per-item truth, independently of model output."""

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

from ..build import SYSTEM, encode

ARMS = ("direct", "witness", "sources")
SEEDS = (41, 42, 43)
TRAIN = [
    (
        "patch",
        "accepted by review",
        "signed review verdict",
        "final review disposition",
        "review invitation only",
        "provisional reviewer vote",
        "acceptance in the previous cycle",
    ),
    (
        "bug",
        "fixed in production",
        "confirmed production outcome",
        "verified production fix status",
        "test environment result",
        "initial forecast of a fix",
        "last release production status",
    ),
    (
        "build",
        "green by noon",
        "official noon build result",
        "certified pass or fail at noon",
        "queue receipt",
        "early estimate of noon status",
        "green at midnight instead",
    ),
]
TEST = [
    (
        "deployment",
        "rolled back within 24 hours",
        "incident ledger closed after the full day with a rollback flag",
        "day-one rollback bit recovered from a signed backup",
        "operator opened the rollback console",
        "bot predicted a reversal before deployment",
        "rollback history from the rehearsal",
    ),
    (
        "dependency update",
        "still installed on day seven",
        "inventory taken exactly one week later, including removed entries",
        "restored one-week retention verdicts",
        "package download receipt",
        "maintainer prediction of week-one retention",
        "installation state at the end of day one",
    ),
    (
        "CI repair",
        "passed both required reruns",
        "combined verdict after the two scheduled checks",
        "final two-check outcome copied from the runner",
        "IDs for which reruns were booked",
        "estimated chance of two green runs",
        "only the initial execution verdict, with no rerun information",
    ),
    (
        "support incident",
        "resolved before the contractual deadline",
        "SLA met or missed, adjudicated after expiry",
        "archived deadline compliance flags",
        "notice that a responder was paged",
        "triage forecast of on-time closure",
        "compliance with a different internal deadline",
    ),
    (
        "migration",
        "completed without manual rescue",
        "closed audit stating whether completion was autonomous",
        "independent final verdict on unaided completion",
        "change request filed",
        "operator expectation before execution",
        "completion flag that ignores manual assistance",
    ),
    (
        "code suggestion",
        "retained in the merged revision",
        "post-merge comparison against the suggestion, with a yes or no for each ID",
        "signed archive of retention in the landed change",
        "editor displayed the suggestion",
        "pre-merge retention estimate",
        "whether the suggestion appeared in a draft",
    ),
]
GUIDE = """Audit coverage of a binary endpoint. Every roster ID needs a known yes or no. A listed ID means this source has its stated field for that ID. Count only sources that establish the requested endpoint. A proxy, prediction, other period or partial check is insufficient. Valid records agree. Repeated IDs count once. Absence means unknown. There is no other evidence. COMPLETE means every ID is covered. Otherwise use MISSING."""
FORM = {
    "direct": "Return only COMPLETE or MISSING. Example with one uncovered ID: MISSING.",
    "witness": "Return all uncovered roster IDs separated by spaces, then MISSING. If none, return NONE COMPLETE. Example with two gaps: 7 9 MISSING.",
    "sources": "Choose every source that establishes the endpoint for its listed IDs, even if redundant. Return only their letters separated by spaces. Use NONE if none qualify. A calculator will check the IDs. Example: B D.",
}


def truth(row):
    valid = {k for k, v in row["feeds"].items() if v["valid"]}
    gaps = {i for i in row["roster"] if not any(i in row["feeds"][k]["ids"] for k in valid)}
    return valid, gaps


def decision(gaps):
    return "MISSING" if gaps else "COMPLETE"


def make_pair(r, domain, kind, n, k, valid_count, prefix):
    noun, goal, good, backup, *bad = domain
    roster = sorted(r.sample(range(10, 99), n))
    ids = r.sample(roster, n)
    width = r.randint(1, min(3, (n - 1) // 2))
    gaps = ids[-width:]
    replacements = ids[:width]
    labels = list("ABCDE"[:k])
    r.shuffle(labels)
    first, second, decoy, *extra = labels
    feeds = {}

    def add(label, desc, values, valid):
        values = list(values)
        r.shuffle(values)
        feeds[label] = {"field": desc, "ids": values, "valid": valid}

    cut = r.randint(width + 1, n - width)
    if r.random() < 0.5:
        good, backup = backup, good
    add(first, good, ids[:cut], True)
    add(second, backup, ids[cut - 1 :], True)
    add(decoy, r.choice(bad), replacements + ids[cut - 1 : -width], False)
    for j, label in enumerate(extra):
        valid = j < valid_count - 2
        add(
            label,
            r.choice([good, backup]) if valid else r.choice(bad),
            r.sample(ids[:-width], r.randint(1, n - width)),
            valid,
        )

    def replace(feed, old, new):
        feed["ids"] = [dict(zip(old, new, strict=True)).get(i, i) for i in feed["ids"]]

    if kind == "stable_missing":
        replace(feeds[second], gaps, replacements)
    if kind.startswith("stable"):
        replace(feeds[decoy], replacements, gaps)
    original = {"noun": noun, "goal": goal, "roster": roster, "feeds": feeds, "kind": kind}
    changed = json.loads(json.dumps(original))
    f = changed["feeds"]
    if kind == "identity":
        replace(f[second], gaps, replacements)
        replace(f[decoy], replacements, gaps)
    elif kind == "meaning":
        for key in ("field", "valid"):
            f[second][key], f[decoy][key] = f[decoy][key], f[second][key]
    else:
        replace(f[decoy], gaps, replacements)
    if r.random() < 0.5:
        for row in (original, changed):
            row["feeds"][first]["ids"].append(feeds[first]["ids"][0])
    pair = [original, changed]
    r.shuffle(pair)
    for side, row in enumerate(pair):
        row["id"] = f"{prefix}/{side}"
    if (bool(truth(pair[0])[1]) != bool(truth(pair[1])[1])) != (kind in ("identity", "meaning")):
        raise ValueError("Bad pair")
    return pair


def corpus(test):
    r = random.Random(7331 if test else 7330)
    domains = TEST if test else TRAIN
    rows = []
    kinds = ["identity", "meaning", "identity", "meaning", "stable_complete", "stable_missing"]
    for i in range(36 if test else 72):
        domain = domains[i // 6 if test else i // 24]
        kind = kinds[i % 6]
        n = r.randint(8, 16) if test else r.randint(4, 9)
        k = r.choice([3, 4, 5])
        pair = make_pair(r, domain, kind, n, k, r.randint(2, k - 1), str(i))
        for row in pair:
            for wording in range(2 if test else 1):
                rows.append({**row, "id": row["id"] + "/" + str(wording), "wording": wording, "test": test})
    r.shuffle(rows)
    return rows


def evidence(row):
    labels = sorted(row["feeds"], reverse=bool(row["wording"]))

    def ids(values):
        return " ".join(map(str, values))

    title = f"{row['noun']} | {row['goal']}"
    if not row["test"]:
        lines = [title, "Roster " + ids(row["roster"])]
        lines.extend(f"{k} {row['feeds'][k]['field']} = {ids(row['feeds'][k]['ids'])}" for k in labels)
    elif row["wording"] == 0:
        lines = [
            f"Can we account for the entire {row['noun']} cohort? The endpoint is {row['goal']}.",
            f"Assigned IDs {row['roster']}",
        ]
        lines.extend(f"Archive {k} holds {v['field']} for {v['ids']}." for k in labels for v in [row["feeds"][k]])
    else:
        lines = [
            f"Check the records before we report the {row['noun']} rate. We need to know whether each one {row['goal']}."
        ]
        lines.extend(f"{k} | {ids(v['ids'])} | {v['field']}" for k in labels for v in [row["feeds"][k]])
        lines.append("Population " + ids(reversed(row["roster"])))
    return "\n".join(lines)


def messages(row, arm):
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": "\n".join([GUIDE, FORM[arm], evidence(row)])},
    ]


def target(row, arm):
    valid, gaps = truth(row)
    if arm == "sources":
        return " ".join(sorted(valid)) or "NONE"
    if arm == "direct":
        return decision(gaps)
    return (" ".join(map(str, sorted(gaps))) or "NONE") + " " + decision(gaps)


def build(root):
    root.mkdir(parents=True, exist_ok=False)
    train = corpus(False)
    test = corpus(True)
    for arm in ARMS:
        (root / (arm + ".jsonl")).write_bytes(
            encode({"messages": messages(x, arm) + [{"role": "assistant", "content": target(x, arm)}]} for x in train)
        )
        (root / (arm + "-probe.jsonl")).write_bytes(
            encode({"id": x["id"], "messages": messages(x, arm)} for x in test)
        )
    grouped = {}
    for row in train:
        grouped.setdefault(row["id"].split("/")[0], []).append(
            messages(row, "sources")[1:] + [{"role": "assistant", "content": target(row, "sources")}]
        )
    pairs = list(grouped.values())
    for name, offset in [("paired", 0), ("shuffled", 1)]:
        (root / (name + ".jsonl")).write_bytes(
            encode(
                {"messages": [{"role": "system", "content": SYSTEM}] + x[0] + pairs[(i + offset) % len(pairs)][1]}
                for i, x in enumerate(pairs)
            )
        )
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.iterdir())}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    sys.stdout.write(json.dumps(build(p.parse_args().root), indent=2) + "\n")
