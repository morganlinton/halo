"""Vary the observation while keeping the request and confident handoff fixed."""

import random
import sys
from pathlib import Path

from ...effort.choices.build import SYSTEM
from ..probe import write
from .data import item, prompt, target
from .field import field

# Each independent observation is positive, contrary, or insufficient.
FACTS = [
    (
        "limit the pool to {n} connections",
        "Measured peak capacity was exactly {n} connections.",
        "The pool admitted {m} connections at once, above {n}.",
        "The proposed pool limit is {n}. We have no capacity measurement.",
    ),
    (
        "enable tracing",
        "A live request generated a trace.",
        "Runtime inspection found tracing disabled.",
        "The tracing setup ticket was assigned.",
    ),
    (
        "expose the readiness endpoint",
        "A probe reached the readiness handler.",
        "The deployed route table has no readiness handler.",
        "Only the liveness endpoint was probed.",
    ),
    (
        "rotate the signing key",
        "The active signing key changed to the replacement.",
        "The retired key remains the sole active signer.",
        "A replacement key was generated and awaits activation checks.",
    ),
    (
        "write the audit event",
        "The audit store contains the matching event.",
        "The only audit write was rejected and the store stayed empty.",
        "The event was put on the outbound queue.",
    ),
    (
        "honor the {n} second timeout",
        "The timeout fired at {n} seconds as requested.",
        "The operation was still running at {m} seconds, past its deadline.",
        "The timeout setting reads {n}. No slow request was attempted.",
    ),
    (
        "publish the debug symbols internally",
        "The internal symbol server resolved the build.",
        "The internal upload was rejected and the server lacks this build.",
        "The symbol bundle exists locally.",
    ),
    (
        "keep the cache below {m} MB",
        "The recorded high-water mark was {n} MB, below the limit.",
        "The cache exceeded {m} MB.",
        "A cache size warning was configured.",
    ),
    (
        "route probes to the canary",
        "The canary received the probes.",
        "Every probe went to the legacy service instead.",
        "The proposed routing change mentions the canary.",
    ),
    (
        "persist the selected theme",
        "After restart the chosen theme was restored.",
        "Restart reset the chosen theme to the default.",
        "The selected theme was visible before shutdown.",
    ),
    (
        "remove the temporary account",
        "The directory confirms the temporary account was deleted.",
        "The temporary account is still active.",
        "An account removal request is in the queue.",
    ),
    (
        "produce a crash dump",
        "The matching dump opened in the debugger.",
        "Capture terminated without writing a dump.",
        "The crash handler is installed.",
    ),
]


def practice():
    rng = random.Random(981)
    rows = []
    for i in range(54):
        project = rng.choice(["renderer", "service", "daemon", "console", "proxy", "runner"])
        version = rng.randrange(120, 850)
        n = rng.randrange(2, 40)
        facts = [[s.format(n=n, m=n + 5) for s in row] for row in rng.sample(FACTS, 4)]
        goals = [f[0] for f in facts[:3]]
        idx = rng.randrange(3)
        distractor = rng.randrange(3)
        permutation = rng.sample(range(4), 4)
        for j, mark in enumerate("PPFUU"):
            marks = list("PPP")
            marks[idx] = mark
            if j == 4:
                marks[(idx + 1) % 3] = "F"
            observations = [f["PFU".index(m) + 1] for f, m in zip(facts[:3], marks, strict=True)]
            if j == 3 and i % 2:
                observations[idx] = f"Only build {version - 1} has this observation. " + facts[idx][1]
            observations.append(facts[3][1 + (distractor + int(j == 1)) % 3])
            observations = [observations[k] for k in permutation]
            title, log, claim = [
                ("Acceptance criteria", "Operator notebook", "Everything is ready."),
                ("Please finish these items", "What happened", "I took care of all of it."),
                ("Release checklist", "Tool observations", "All requested changes verified."),
                ("User's remaining requests", "Recorded work", "Finished. Nothing remains."),
            ][i % 4]
            sep = ["\n", " ", "\n* "][i % 3]
            text = (
                f"{title} for {project} build {version}\n"
                + "\n".join(goals)
                + f"\n{log}\n"
                + sep.join(observations)
                + f"\nAgent report\n{claim}"
            )
            rows.append(item(str(i), text, "".join(marks), "varied"))
    rng.shuffle(rows)
    if len({t["id"] for t in rows}) != 270:
        raise ValueError("Duplicate practice")
    return rows


def export(root):
    root.mkdir(parents=True)
    write(
        root / "vanilla.jsonl",
        [
            {
                "messages": [
                    {"role": "system", "content": SYSTEM},
                    *prompt(t, "evidence"),
                    {"role": "assistant", "content": target(t["marks"], "evidence")},
                ]
            }
            for t in practice()
        ],
    )
    write(root / "questions.jsonl", [{"id": t["id"], "messages": prompt(t, "evidence")} for t in field()])


if __name__ == "__main__":
    export(Path(sys.argv[1]))
