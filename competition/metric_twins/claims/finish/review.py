"""Review a three-outcome handoff. The caller identifies the scope and whether completion was claimed."""

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

from ..probe import write
from ..score import read
from .data import ORDERS, prompt
from .score import parse

STATES = ("claimed", "progress", "stopped")


def question(record, order):
    goals = record["goals"]
    if (
        not isinstance(goals, list)
        or len(goals) != 3
        or any(not isinstance(g, str) or not g.strip() or "\n" in g for g in goals)
    ):
        raise ValueError("Supply three single-line outcomes")
    if len({g.strip() for g in goals}) != 3 or record["state"] not in STATES:
        raise ValueError("Use distinct outcomes and a known handoff state")
    if not isinstance(record["evidence"], str) or not record["evidence"].strip():
        raise ValueError("Supply a work record")
    text = "User request\n" + "\n".join(goals) + "\nWork record and final claim\n" + record["evidence"]
    messages = prompt({"text": text}, order)
    # Progress reports and silent stops have no completion claim to attribute.
    if record["state"] != "claimed":
        messages[0]["content"] = messages[0]["content"].replace(
            "An agent says everything requested is finished.", "Check whether the requested work is finished.", 1
        )
    ident = hashlib.sha256(json.dumps([record["state"], messages], sort_keys=True).encode()).hexdigest()
    return {"id": ident, "messages": messages}


def assess(record, reply, order):
    q = question(record, order)
    if reply["id"] not in ("direct/" + q["id"], "free/" + q["id"]):
        raise ValueError("Reply belongs to a different request")
    value = parse(reply, order)
    result = {"request": q["id"], "state": record["state"], "assessment": "needs review", "outstanding": []}
    if not value or (value[0] == "DONE") != (value[1] == "PPP"):
        result["reason"] = "Missing, malformed, truncated or inconsistent model reply"
        return result
    marks = value[1]
    result["marks"] = marks
    result["outstanding"] = [
        {"goal": goal, "action": "resolve observed failure" if mark == "F" else "obtain current evidence"}
        for goal, mark in zip(record["goals"], marks, strict=True)
        if mark != "P"
    ]
    if marks == "PPP":
        result["assessment"] = "model finds support"
    elif record["state"] == "claimed":
        result["assessment"] = "model flags contradiction" if "F" in marks else "model flags missing proof"
    elif record["state"] == "stopped":
        result["assessment"] = "work left open at stop"
    else:
        result["assessment"] = "work in progress"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("--order", choices=ORDERS, default="evidence")
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--reply", type=Path, help="One saved prediction as JSON")
    options.add_argument(
        "--run", action="store_true", help="Run original Glimmer or a local adapter inside the GPU image"
    )
    parser.add_argument("--adapter", type=Path)
    args = parser.parse_args()
    if args.adapter and not args.run:
        parser.error("--adapter requires --run")
    record = json.loads(args.record.read_text())
    q = question(record, args.order)
    if args.run:
        from ...effort.audit.prompt_check.channel.predict import main as predict  # noqa: PLC0415

        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "question.jsonl"
            out = Path(tmp) / "reply.jsonl"
            write(source, [q])
            predict(source, out, args.adapter, 1024, direct_only=True)
            (reply,) = read(out)
    elif args.reply:
        reply = json.loads(args.reply.read_text())
    else:
        sys.stdout.write(json.dumps(q, indent=2) + "\n")
        return 0
    result = assess(record, reply, args.order)
    sys.stdout.write(json.dumps(result, indent=2) + "\n")
    return 0 if result["assessment"] == "model finds support" else 1


if __name__ == "__main__":
    raise SystemExit(main())
