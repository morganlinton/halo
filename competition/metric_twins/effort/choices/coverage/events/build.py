"""Two candidate events, one field, and a separate roster calculation."""

import hashlib
import json
import random
import sys
from pathlib import Path

from ..build import SYSTEM, encode
from ..eligibility.build import TRAIN as EARLIER

# Domain, two requested outcomes, corresponding definitive fields and a decoy.
TRAIN = [
    *EARLIER,
    ("package", "was built", "was uploaded", "build verdict", "upload confirmation", "upload queue position"),
    ("ticket", "was assigned", "was closed", "assignment flag", "closure disposition", "priority"),
    ("branch", "was created", "was deleted", "creation verdict", "deletion verdict", "suggested name"),
    (
        "lint",
        "passed style checks",
        "passed type checks",
        "formatter compliance",
        "type checker verdict",
        "number of files",
    ),
    ("cache", "had a lookup", "returned a hit", "lookup occurrence", "hit or miss result", "cache size"),
    ("task", "used a tool", "used a human", "tool usage flag", "human intervention flag", "available tools"),
    ("run", "was interrupted", "was resumed", "interruption flag", "resumption flag", "predicted duration"),
    ("review note", "was read", "was addressed", "read receipt flag", "resolution flag", "author role"),
    (
        "benchmark",
        "passed accuracy target",
        "passed latency target",
        "quality threshold verdict",
        "speed threshold verdict",
        "estimated runtime",
    ),
    ("change", "was proposed", "was accepted", "proposal recorded flag", "acceptance decision", "review schedule"),
    ("fix", "was reverted", "was backported", "revert status", "backport status", "target release"),
    (
        "session",
        "used retrieval",
        "used planning",
        "retrieval invocation flag",
        "planner invocation flag",
        "enabled features",
    ),
]
DEV = [
    (
        "translation",
        "was generated",
        "was checked by a speaker",
        "generation verdict",
        "native review completion",
        "language guess",
    ),
    ("archive", "was compressed", "was restored", "compression outcome", "restore outcome", "planned size"),
    ("diagram", "rendered", "passed visual review", "renderer result", "visual approval verdict", "image dimensions"),
    (
        "issue",
        "was reproduced",
        "was prioritized",
        "reproduction verdict",
        "triage priority assigned flag",
        "reporter name",
    ),
]
TEST = [
    (
        "agent edit",
        "changed the intended file",
        "left unrelated files untouched",
        "target path changed flag",
        "no out-of-scope edits verdict",
        "proposed file list",
    ),
    (
        "model routing",
        "requested the expensive model",
        "actually ran on the expensive model",
        "premium tier requested flag",
        "premium backend served flag",
        "recommended tier",
    ),
    (
        "reasoning",
        "requested high effort",
        "used more than 1000 reasoning tokens",
        "high setting requested flag",
        "measured reasoning count above 1000 flag",
        "suggested effort",
    ),
    (
        "tool call",
        "received permission",
        "finished successfully",
        "authorization decision",
        "execution success verdict",
        "tool description",
    ),
    (
        "agent answer",
        "included a file citation",
        "included a line number",
        "path citation present flag",
        "line reference present flag",
        "likely source path",
    ),
    (
        "code search",
        "retrieved the relevant file",
        "used it in the final patch",
        "target in search results flag",
        "target used in submitted diff flag",
        "search query",
    ),
    (
        "test suite",
        "discovered the test",
        "executed the test",
        "listed by discovery flag",
        "execution observed flag",
        "estimated test length",
    ),
    (
        "agent task",
        "finished without a person",
        "passed independent inspection",
        "zero human intervention verdict",
        "external quality verdict",
        "agent self rating",
    ),
    (
        "context",
        "hit the context limit",
        "lost earlier messages",
        "window ceiling reached flag",
        "prior messages discarded flag",
        "configured window size",
    ),
    (
        "generated code",
        "passed on Linux",
        "passed on macOS",
        "Linux runner verdict",
        "Mac runner verdict",
        "requested operating system",
    ),
    (
        "agent retry",
        "was initiated automatically",
        "used a different model",
        "automatic trigger flag",
        "backend changed flag",
        "retry policy",
    ),
    (
        "pull request",
        "received an automated comment",
        "received a human comment",
        "bot reply present flag",
        "person replied flag",
        "reviewer suggestions",
    ),
]
RULE = "A field records a definitive yes or no only for the events it explicitly measures. Do not infer related events. Include redundant measurements."
INSTRUCTIONS = {
    "direct": "Does the field establish the requested event? Y yes, N no.",
    "event": "Name everything the field establishes. A first only, B second only, C both, D neither.",
}
LABELS = "DABC"


def records(split):
    rng = random.Random({"train": 141, "dev": 142, "test": 143}[split])
    yield from generate(split, {"train": TRAIN, "dev": DEV, "test": TEST}[split], rng)


def generate(split, domains, rng):
    for i, (domain, a, b, x, y, z) in enumerate(domains):
        roster = rng.sample(range(100, 999), 8)
        fields = [(x, 1), (y, 2), (f"separate verdicts for {x} and {y}", 3), (z, 0)]
        if split != "train" and i % 3 == 1:
            fields[2] = (f"another export of {x}", 1)
        if split != "train" and i % 3 == 2:
            fields[3] = (f"independent copy of {y}", 2)
        rng.shuffle(fields)
        for view in range(1 if split == "train" else 2):
            reverse = bool(i % 2) ^ bool(view)
            goals = [b, a] if reverse else [a, b]
            for side in (1, 2):
                target = 3 - side if reverse else side
                for j, (field, mask) in enumerate(fields):
                    code = 3 - mask if reverse and mask in (1, 2) else mask
                    ids = roster[:]
                    if mask == 1 and i % 4 in (1, 3) or mask == 2 and i % 4 in (0, 3):
                        ids = ids[:-1]
                    if mask in (1, 2) and any(m == 3 for _, m in fields):
                        ids = ids[3:]
                    if mask == 3:
                        ids = ids[:4]
                    yield {
                        "id": f"{split}/{i}/{view}/{side}/{j}",
                        "domain": domain,
                        "goals": goals,
                        "field": field,
                        "target": target,
                        "code": code,
                        "ids": ids,
                        "roster": roster,
                    }


def question(r):
    a, b = r["goals"]
    t = r["goals"][r["target"] - 1]
    f = r["field"]
    split, _, view, _, _ = r["id"].split("/")
    if split == "train":
        return f"First: {a}. Second: {b}. Requested: {t}. Field: {f}."
    if split == "dev":
        return (
            f"Check {t}. Options in order: {a} / {b}. Source: {f}."
            if view == "0"
            else f"Source {f}. First {a}, second {b}. Need {t}."
        )
    return (
        f"The log contains {f}. Event one means {a}. Event two means {b}. We are measuring whether it {t}."
        if view == "0"
        else f"Audit whether it {t}. Compare (1) {a} and (2) {b}. Inspect this column: {f}."
    )


def answer(r, arm):
    return LABELS[r["code"]] if arm == "event" else ("Y" if r["code"] & r["target"] else "N")


def turn(r, arm):
    return [
        {"role": "user", "content": r["domain"] + " | " + question(r)},
        {"role": "assistant", "content": answer(r, arm)},
    ]


def practice():
    train = list(records("train"))
    random.Random(170).shuffle(train)
    demos = [next(r for r in train if r["code"] == c and r["target"] == (2 if c == 3 else 1)) for c in range(4)]
    return train, demos


def prepare(root):
    root.mkdir(parents=True, exist_ok=False)
    train, demos = practice()
    probe = []
    for arm, instruction in INSTRUCTIONS.items():
        system = [{"role": "system", "content": SYSTEM + " " + RULE + " " + instruction + " Reply with one letter."}]
        (root / f"{arm}.jsonl").write_bytes(encode({"messages": system + turn(r, arm)} for r in train))
        prefix = system + sum((turn(r, arm) for r in demos), [])
        for split in ("dev", "test"):
            for r in records(split):
                probe.append({"id": arm + "/" + r["id"], "messages": prefix + turn(r, arm)[:1]})
    (root / "probe.jsonl").write_bytes(encode(probe))
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.iterdir())}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(prepare(Path(sys.argv[1])), indent=2) + "\n")
