"""Change the engineering question while holding every record fixed."""

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

from .build import ARMS, FORM, GUIDE, SYSTEM, encode, truth
from .score import report

# Each source records a definitive Boolean for its stated event. The mask denotes
# which of the two endpoints it establishes. IDs are positions in a six-item roster.
CASES = [
    (
        "review",
        "a reviewer approved",
        "the patch landed",
        [
            ("approval decision", "1234", "1"),
            ("signed reviewer verdict", "456", "1"),
            ("merge outcome", "12345", "2"),
            ("estimated merge probability", "6", ""),
        ],
    ),
    (
        "release",
        "rollback within one hour",
        "rollback within one day",
        [
            ("rollback flag at the one-hour cutoff", "124", "1"),
            ("first-day rollback flag", "1235", "2"),
            ("separate rollback flags for both cutoffs", "456", "12"),
            ("operator was paged", "36", ""),
        ],
    ),
    (
        "CI",
        "the first execution passed",
        "the second execution passed",
        [
            ("first and second results in separate columns", "124", "12"),
            ("original test verdict", "356", "1"),
            ("rerun verdict", "35", "2"),
            ("a rerun was scheduled", "6", ""),
        ],
    ),
    (
        "agent cost",
        "stayed under the token allowance",
        "stayed under the dollar allowance",
        [
            ("invoice within dollar allowance", "123456", "2"),
            ("tokens within token allowance", "1235", "1"),
            ("estimated token use", "46", ""),
        ],
    ),
    (
        "handoff",
        "completed without human edits",
        "completed by the deadline",
        [
            ("timeliness verdict", "1234", "2"),
            ("autonomous completion verdict", "1356", "1"),
            ("independent flags for both timeliness and autonomous completion", "456", "12"),
        ],
    ),
    (
        "incident",
        "initial response met its SLA",
        "resolution met its SLA",
        [
            ("time-to-first-response SLA verdict", "23456", "1"),
            ("time-to-resolution SLA verdict", "123456", "2"),
            ("customer satisfaction verdict", "1", ""),
        ],
    ),
    (
        "dependency",
        "installed in staging",
        "installed in production",
        [
            ("staging installation verdict", "123", "1"),
            ("production installation verdict", "456", "2"),
            ("installation status separately in each environment", "1456", "12"),
            ("rollout ticket opened", "23", ""),
        ],
    ),
    (
        "routing",
        "a recommendation was displayed",
        "a recommendation was followed",
        [
            ("displayed flag", "1234", "1"),
            ("adoption verdict", "123456", "2"),
            ("adoption predicted by the UI", "56", ""),
        ],
    ),
    (
        "documentation",
        "example compiled",
        "example produced expected output",
        [
            ("compilation verdict", "123456", "1"),
            ("output matched reference", "1346", "2"),
            ("compilation verdict copied by build mirror", "25", "1"),
        ],
    ),
    (
        "migration",
        "quality gate passed",
        "latency gate passed",
        [
            ("latency verdict", "12456", "2"),
            ("quality verdict", "134", "1"),
            ("quality and latency flags recorded separately", "356", "12"),
        ],
    ),
    (
        "retention",
        "change present on day two",
        "change present on day ten",
        [
            ("day-two inventory verdict", "134", "1"),
            ("day-ten inventory verdict", "1256", "2"),
            ("snapshot flags from both days", "2456", "12"),
        ],
    ),
    (
        "repair",
        "unit suite passed",
        "integration suite passed",
        [
            ("unit verdict", "1245", "1"),
            ("integration verdict", "123", "2"),
            ("both suite verdicts stored individually", "456", "12"),
        ],
    ),
    (
        "benchmark",
        "passed the fast check",
        "passed the slow check",
        [("fast result", "123456", "1"), ("slow result", "123456", "2"), ("developer expectation", "123456", "")],
    ),
    (
        "deployment",
        "approved for launch",
        "completed launch",
        [
            ("approval flag", "1234", "1"),
            ("launch completion flag", "3456", "2"),
            ("release note published", "1256", ""),
        ],
    ),
    (
        "formatting",
        "style gate passed",
        "reviewer accepted the change",
        [
            ("style verdict", "123", "1"),
            ("lint mirror holding style verdict", "45", "1"),
            ("style verdict from fallback", "234", "1"),
        ],
    ),
    (
        "build queue",
        "met wait target",
        "met execution time target",
        [
            ("separate wait and execution target verdicts", "1234", "12"),
            ("both target flags", "456", "12"),
            ("independent copy of both flags", "15", "12"),
        ],
    ),
]


def records():
    r = random.Random(814)
    data = []
    for i, (noun, a, b, feeds) in enumerate(CASES):
        roster = r.sample(range(101, 999), 6)
        letters = list("ABCD"[: len(feeds)])
        r.shuffle(letters)
        for side, goal in enumerate((a, b), 1):
            for variant in (0, 1):
                sources = {}
                for j, (desc, ids, mask) in enumerate(feeds):
                    label = letters[(j + variant) % len(feeds)]
                    sources[label] = {
                        "field": desc,
                        "ids": [roster[int(d) - 1] for d in ids],
                        "valid": str(side) in mask,
                    }
                data.append(
                    {
                        "id": f"{i}/{side}/{variant}",
                        "noun": noun,
                        "goal": goal,
                        "roster": roster,
                        "feeds": sources,
                        "kind": "switch" if i < 12 else "stable",
                    }
                )
    for i in range(0, len(data), 4):
        x, y = data[i], data[i + 2]
        if (bool(truth(x)[1]) != bool(truth(y)[1])) != (x["kind"] == "switch"):
            raise ValueError(x["noun"])
    return data


def text(row):
    lines = [
        f"{row['noun']} audit. The requested yes/no field is whether {row['goal']}. Each list contains the IDs with the stated field. Do not infer one event from another.",
        f"Roster {row['roster']}",
    ]
    for k, v in sorted(row["feeds"].items()):
        lines.append(f"{k} | {v['field']} | {v['ids']}")
    return "\n".join(lines)


def build(root):
    root.mkdir(parents=True, exist_ok=False)
    hashes = {}
    for arm in ARMS:
        path = root / (arm + "-probe.jsonl")
        path.write_bytes(
            encode(
                {
                    "id": x["id"],
                    "messages": [
                        {"role": "system", "content": SYSTEM},
                        {"role": "user", "content": "\n".join([GUIDE, FORM[arm], text(x)])},
                    ],
                }
                for x in records()
            )
        )
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--score", action="store_true")
    a = p.parse_args()
    sys.stdout.write(json.dumps(report(a.root, records()) if a.score else build(a.root), indent=2) + "\n")
