"""Generate independent field judgments and reconstruct paired coverage decisions."""

import hashlib
import json
import random
import sys
from pathlib import Path

from ..build import SYSTEM, encode

# Each tuple names two goals, two corresponding definitive fields and a distractor.
TRAIN = [
    ("review", "approved", "merged", "approval decision", "merge result", "requested reviewers"),
    (
        "tests",
        "passed initially",
        "passed on retry",
        "first attempt verdict",
        "second attempt verdict",
        "scheduled retry",
    ),
    ("release", "deployed", "rolled back", "deployment status", "rollback status", "planned rollout"),
    ("cost", "met token limit", "met time limit", "token budget verdict", "elapsed time verdict", "forecast cost"),
    ("handoff", "needed human edits", "needed escalation", "human edit flag", "escalation flag", "assigned engineer"),
    (
        "incident",
        "responded on time",
        "resolved on time",
        "first response SLA verdict",
        "resolution SLA verdict",
        "survey result",
    ),
]
TEST = [
    (
        "migration",
        "finished copying data",
        "passed reconciliation",
        "transfer completion flag",
        "source and destination agree flag",
        "expected row count",
    ),
    (
        "agent patch",
        "built successfully",
        "fixed the bug",
        "compiler exit verdict",
        "original reproducer now passes flag",
        "agent confidence estimate",
    ),
    (
        "job",
        "started before deadline",
        "finished before deadline",
        "on-time dispatch verdict",
        "on-time completion verdict",
        "queue depth",
    ),
    (
        "suggestion",
        "was shown to developer",
        "was inserted into editor",
        "display confirmation",
        "insertion confirmation",
        "ranking score",
    ),
    (
        "change",
        "passed unit checks",
        "passed integration checks",
        "isolated test suite verdict",
        "cross-service suite verdict",
        "planned test matrix",
    ),
    (
        "repair",
        "removed the symptom",
        "survived a week without recurrence",
        "immediate recovery verdict",
        "seven-day durability verdict",
        "predicted recurrence",
    ),
    (
        "agent run",
        "stayed under dollar cap",
        "stayed under tool call cap",
        "invoice compliance flag",
        "action count compliance flag",
        "estimated tokens",
    ),
    (
        "documentation",
        "contained runnable snippets",
        "matched the current interface",
        "example execution verdict",
        "API consistency verdict",
        "last modified date",
    ),
]
RULE = "A field qualifies only if it records a definitive yes or no for the requested event. Include redundant evidence. Do not infer one event from another. Reply Y or N."


def fields(d):
    _, _, _, a, b, c = d
    return [(a, 1), (b, 2), (f"separate flags for {a} and {b}", 3), (c, 0)]


def turn(d, side, field):
    return [
        {"role": "user", "content": f"{d[0]} | target {d[side]} | field {field[0]}"},
        {"role": "assistant", "content": "Y" if field[1] & side else "N"},
    ]


def practice():
    rng = random.Random(129)
    pairs = []
    for repeat in range(12):
        for d in TRAIN:
            f = fields(d)[repeat % 4]
            turns = [turn(d, i, f) for i in (1, 2)]
            for side, q in enumerate(turns, 1):
                if repeat >= 4:
                    q[0]["content"] = (
                        f"Does {f[0]} establish whether the {d[0]} item {d[side]}?"
                        if repeat < 8
                        else f"Log entry: {f[0]}. Requested outcome: {d[side]}. Count this source?"
                    )
            rng.shuffle(turns)
            pairs.append(turns)
    return pairs


def cases():
    rng = random.Random(2957)
    for i, d in enumerate(TEST):
        for j in range(4):
            roster = rng.sample(range(100, 999), 8)
            # First two cases change completeness. Last two stay complete or incomplete.
            lists = [
                roster[3:7] + ([roster[-1]] if j in (0, 2) else []),
                roster[3:7] + ([roster[-1]] if j in (1, 2) else []),
                roster[:4],
                roster[:],
            ]
            # Alternate redundant or absent shared evidence, varying source counts.
            fs = fields(d)
            if i % 2:
                lists[0] += roster[:3]
                lists[1] += roster[:3]
                fs[2] = (f"independent copy of {d[3 + j % 2]}", 1 + j % 2)
            order = rng.sample(range(4), 4)
            for side in (1, 2):
                for view in (0, 1):
                    feeds = {}
                    for pos, k in enumerate(order):
                        letter = "ABCD"[(pos + view) % 4]
                        feeds[letter] = {"field": fs[k][0], "ids": lists[k], "valid": bool(fs[k][1] & side)}
                    yield {
                        "id": f"{4 * i + j}/{side}/{view}",
                        "kind": d[0],
                        "goal": d[side],
                        "roster": roster,
                        "feeds": feeds,
                    }


def prepare(root):
    root.mkdir(parents=True, exist_ok=False)
    system = [{"role": "system", "content": SYSTEM + " " + RULE}]
    pairs = practice()
    for name, offset in [("ordinary", None), ("matched", 0), ("shuffled", 1)]:
        chats = (
            [q for pair in pairs for q in pair]
            if offset is None
            else [a + pairs[(i + offset) % len(pairs)][1] for i, (a, _) in enumerate(pairs)]
        )
        (root / f"{name}.jsonl").write_bytes(encode({"messages": system + q} for q in chats))
    demos = sum((pairs[i][0] + pairs[i][1] for i in (0, 7)), [])
    prompts = []
    for row in cases():
        for k, v in sorted(row["feeds"].items()):
            case, _, view = map(int, row["id"].split("/"))
            goal, field = row["goal"], v["field"]
            question = [
                f"We need to know whether each item {goal}. Does archive {k} qualify? It contains {field}.",
                f"Archive {k} records {field}. Can we use it to determine whether an item {goal}?",
                f"An analyst wants the fraction that {goal}. Include source {k} ({field}) as definitive evidence?",
                f"Would {field} in table {k} settle the question of whether an item {goal}?",
            ][(case % 4 + view) % 4]
            text = f"Audit of {row['kind']}. {question}"
            prompts.append(
                {"id": row["id"] + "/" + k, "messages": system + demos + [{"role": "user", "content": text}]}
            )
    (root / "probe.jsonl").write_bytes(encode(prompts))
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.iterdir())}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(prepare(Path(sys.argv[1])), indent=2) + "\n")
