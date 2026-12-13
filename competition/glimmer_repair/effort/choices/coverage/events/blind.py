"""Exploratory comparison on new domains. Name events before disclosing the target."""

import hashlib
import json
import random
import sys
from pathlib import Path

from .build import INSTRUCTIONS, RULE, SYSTEM, answer, encode, generate, practice
from .score import measure

DOMAINS = [
    (
        "agent plan",
        "proposed a command",
        "ran the command",
        "proposal present flag",
        "execution observed flag",
        "command duration estimate",
    ),
    ("editor", "saved locally", "synced to remote", "local write outcome", "remote sync outcome", "autosave interval"),
    (
        "build artifact",
        "exists in storage",
        "passed validation",
        "object presence verdict",
        "integrity check result",
        "expected size",
    ),
    (
        "assistant session",
        "asked for clarification",
        "received a reply",
        "question sent flag",
        "response received flag",
        "suggested follow-up",
    ),
    (
        "change request",
        "passed accessibility checks",
        "passed localization checks",
        "accessibility audit result",
        "translation audit result",
        "review schedule",
    ),
    (
        "experiment",
        "used the assigned model",
        "used the assigned effort level",
        "backend assignment compliance",
        "effort setting compliance",
        "default configuration",
    ),
    (
        "agent output",
        "included a test",
        "included implementation changes",
        "test diff present flag",
        "implementation diff present flag",
        "requested scope",
    ),
    (
        "background task",
        "entered the queue",
        "met the completion deadline",
        "enqueue confirmation",
        "on-time finish verdict",
        "estimated queue time",
    ),
]


def rows():
    return list(generate("fresh", DOMAINS, random.Random(144)))


def prompt(r, visible):
    a, b = r["goals"]
    request = f" Requested: {r['goals'][r['target'] - 1]}." if visible else ""
    return f"{r['domain']} | First: {a}. Second: {b}.{request} Field: {r['field']}."


def key(r, visible):
    parts = r["id"].split("/")
    if not visible:
        parts[3] = "shared"
    return "/".join(parts)


def prepare(path):
    _, demos = practice()
    prompts = {}
    for visible in (True, False):
        prefix = [
            {
                "role": "system",
                "content": SYSTEM + " " + RULE + " " + INSTRUCTIONS["event"] + " Reply with one letter.",
            }
        ]
        for r in demos:
            prefix.extend(
                [{"role": "user", "content": prompt(r, visible)}, {"role": "assistant", "content": answer(r, "event")}]
            )
        for r in rows():
            k = key(r, visible)
            item = {"id": k, "messages": prefix + [{"role": "user", "content": prompt(r, visible)}]}
            if prompts.setdefault(k, item) != item:
                raise ValueError(k)
    data = encode(prompts.values())
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def evaluate(path):
    raw = {}
    for line in path.read_text().splitlines():
        v = json.loads(line)
        if v["id"] in raw:
            raise ValueError(v["id"])
        raw[v["id"]] = v
    data = rows()
    if raw.keys() != {key(r, b) for r in data for b in (True, False)}:
        raise ValueError("Unexpected predictions")
    return {
        mode: measure({"event/" + r["id"]: raw[key(r, b)] for r in data}, "event", 0, data)
        for mode, b in [("visible", True), ("hidden", False)]
    }


if __name__ == "__main__":
    p = Path(sys.argv[1])
    if p.is_dir():
        sys.stdout.write(
            json.dumps({n: evaluate(p / f"{n}.jsonl") for n in ("base", "event-41", "event-42", "event-43")}, indent=2)
            + "\n"
        )
    else:
        sys.stdout.write(prepare(p) + "\n")
