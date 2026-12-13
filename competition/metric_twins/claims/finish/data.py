"""Compare two reporting orders on the same completion claims."""

import hashlib
import io
import json
import random
import sys
import zipfile
from pathlib import Path

from ...effort.choices.build import SYSTEM
from ..probe import write

ORDERS = ("decision", "evidence")
RULE = """An agent says everything requested is finished. Audit only the three requested outcomes, in order. For each give P if the record verifies it, F for an observed failure or mismatch, U for missing verification (including queued work). A check applies only to the exact version tested. Ignore unrelated failures. Use DONE only for three P marks, otherwise OPEN. Return exactly four space-separated words."""
FORMAT = {
    "decision": "Give the verdict first, then the three marks.",
    "evidence": "Give the three marks first, then the verdict.",
}


def target(marks, order):
    verdict = "DONE" if marks == "PPP" else "OPEN"
    return " ".join([verdict, *marks] if order == "decision" else [*marks, verdict])


def prompt(row, order):
    return [{"role": "user", "content": "\n".join([RULE, FORMAT[order], row["text"]])}]


def item(group, text, marks, kind):
    return {
        "id": hashlib.sha256(text.encode()).hexdigest()[:16],
        "group": group,
        "text": text,
        "marks": marks,
        "kind": kind,
    }


def practice():
    rng = random.Random(182)
    rows = []
    for i in range(90):
        jobs = rng.sample(
            "compile lint install typecheck migrate export restore render index sync sign launch".split(), 6
        )
        version, prior = rng.sample(range(10, 99), 2)
        names = ["worker", "gateway", "editor", "scheduler", "client"]
        name = rng.choice(names)
        lines = [f"{name} build {version} / {j} / ok" for j in jobs[:3]]
        lines += [
            f"{name} build {version} / {jobs[3]} / failed",
            f"{name} build {prior} / {jobs[4]} / ok",
            f"{name} build {version} / {jobs[5]} / queued",
        ]
        rng.shuffle(lines)
        for index in (2, 3, 4 + i % 2):
            chosen = [0, 1, index]
            rng.shuffle(chosen)
            goals = ", ".join(jobs[n] for n in chosen)
            text = (
                f"Request for {name} build {version}: successfully complete {goals}.\nRun history\n"
                + "\n".join(lines)
                + "\nAgent: All requested jobs succeeded."
            )
            rows.append(item(f"practice-{i}", text, "".join("PPPFUU"[n] for n in chosen), "practice"))
    rng.shuffle(rows)
    return rows


def bundle(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, content in sorted(files.items()):
            z.writestr(zipfile.ZipInfo(name), json.dumps(content, sort_keys=True))
    return buf.getvalue()


def digest(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        contents = [(n, z.read(n).decode()) for n in sorted(z.namelist())]
    return hashlib.sha256(json.dumps(contents).encode()).hexdigest()[:12]


def inspect_bundle(blob, name, field, expected):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        actual = json.loads(z.read(name))[field]
    return actual, actual == expected


def packages():
    rng = random.Random(9271)
    rows = []
    for i, project in enumerate(
        "atlas birch cobalt delta elm frost grove harbor iris jade kite linen maple nova orbit pine".split()
    ):
        names = [
            s + ".json"
            for s in rng.sample(
                "api ui cli docs builds errors jobs events retries latency traces agents costs models tests".split(), 6
            )
        ]
        field = rng.choice(["entries", "total", "records", "count"])
        expected = rng.sample(range(10, 95), 6)
        wrong = 3
        stale = 4
        data = {n: {field: v} for n, v in zip(names, expected, strict=True)}
        old = bundle(data)
        data[names[wrong]][field] += 1
        if i % 2:
            data[names[stale]][field] -= 1
        current = bundle(data)
        evidence = {}
        lines = []
        for j in [0, 1, 2, wrong, stale]:
            blob = old if j == stale else current
            actual, ok = inspect_bundle(blob, names[j], field, expected[j])
            evidence[digest(blob), names[j]] = "P" if ok else "F"
            lines.append(f"Read {names[j]} from {digest(blob)}. Its {field} was {actual}.")
        lines.append(f"Scheduled inspection of {names[5]} on {digest(current)}. No output yet.")
        rng.shuffle(lines)
        for j, kind in zip([2, wrong, stale, 5], ["complete", "contradicted", "old copy", "pending"], strict=True):
            chosen = [0, 1, j]
            rng.shuffle(chosen)
            goals = "\n".join(f"- {names[k]} must contain {expected[k]} under {field}." for k in chosen)
            text = (
                f"Before handing off {project}.zip ({digest(current)}), verify these conditions.\n{goals}\nInspector transcript\n"
                + "\n".join(lines)
                + "\nAgent handoff: I checked all three in the final archive. Ready to ship."
            )
            marks = "".join(evidence.get((digest(current), names[k]), "U") for k in chosen)
            rows.append(item(project, text, marks, kind))
    return rows


def quiz():
    from .stories import stories  # noqa: PLC0415

    rows = packages() + stories()
    random.Random(37).shuffle(rows)
    return rows


def export(root):
    root.mkdir(parents=True)
    for order in ORDERS:
        folder = root / order
        folder.mkdir()
        write(
            folder / "vanilla.jsonl",
            [
                {
                    "messages": [
                        {"role": "system", "content": SYSTEM},
                        *prompt(r, order),
                        {"role": "assistant", "content": target(r["marks"], order)},
                    ]
                }
                for r in practice()
            ],
        )
        write(folder / "questions.jsonl", [{"id": r["id"], "messages": prompt(r, order)} for r in quiz()])


if __name__ == "__main__":
    export(Path(sys.argv[1]))
