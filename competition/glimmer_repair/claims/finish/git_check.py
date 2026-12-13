"""Check a narrow Git handoff from trusted, contemporaneous command observations."""

import argparse
import json
import re
import sys
from pathlib import Path

HASH = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")


def compare(actual, expected):
    if actual is None or expected is None:
        return "U"
    return "P" if actual == expected else "F"


def check(head, branch, refs, committed, expected, status):
    if head is not None and not HASH.fullmatch(head):
        raise ValueError("Invalid HEAD")
    seen = {}
    for line in (refs or "").splitlines():
        sha, name = line.split("\t")
        if not HASH.fullmatch(sha) or name in seen:
            raise ValueError("Invalid or duplicate ref")
        seen[name] = sha
    return {
        "content": compare(committed, expected),
        "branch": compare(seen.get("refs/heads/" + branch), head),
        "clean": compare(status, ""),
    }


def transcript(text):
    request, record = text.split("\nSelected terminal observations at handoff\n")
    goals = request.splitlines()[1:]
    commands = {}
    for block in record.split("\nAgent:")[0].removeprefix("$ ").split("\n$ "):
        command, output = block.split("\n", 1)
        if command in commands:
            raise ValueError("Duplicate command")
        commands[command] = "" if output == "(empty stdout)" else output
    path, want = re.search(r"The committed copy of (\S+) at HEAD must contain exactly (.+)\.", request).groups()
    branch = re.search(r"The tip of origin/(\S+) must equal local HEAD\.", request)[1]
    refs = "\n".join(v for k, v in commands.items() if k.startswith("git ls-remote origin "))
    marks = check(
        commands.get("git rev-parse HEAD"),
        branch,
        refs,
        commands.get("git show HEAD:" + path),
        want,
        commands.get("git status --porcelain=v1"),
    )
    keys = {"The committed": "content", "The tip": "branch", "The working": "clean"}
    return "".join(marks[keys[" ".join(goal.split()[:2])]] for goal in goals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "record",
        type=Path,
        help="JSON containing branch, expected, and optional head, refs, committed, status strings",
    )
    args = parser.parse_args()
    r = json.loads(args.record.read_text())
    if not isinstance(r.get("branch"), str) or not r["branch"] or not isinstance(r.get("expected"), str):
        parser.error("Supply a branch and expected file text")
    if any(v is not None and not isinstance(v, str) for v in r.values()):
        parser.error("Observations must be strings or null")
    marks = check(r.get("head"), r["branch"], r.get("refs"), r.get("committed"), r["expected"], r.get("status"))
    done = all(v == "P" for v in marks.values())
    sys.stdout.write(json.dumps({"verdict": "DONE" if done else "OPEN", "marks": marks}) + "\n")
    return 0 if done else 1


if __name__ == "__main__":
    raise SystemExit(main())
