"""Train on ordinary or distinguishing tests. Grade paired decisions and actual repairs separately."""

import json
import random
import re
from pathlib import Path

from ....probe import write
from ...evidence.run import digest
from ..audit import replay
from ..practice import measure
from .domain import Pair, Rule, practice, private, quiz
from .engine import Session, output

ROOT = Path(__file__).parent
ARMS = ("ordinary", "distinguish")
SEEDS = (307, 349, 401)


def rename(pair):
    letters = pair.alphabet
    table = str.maketrans(letters, letters[1:] + letters[:1])
    reverse = str.maketrans(letters[1:] + letters[:1], letters)

    def change(rule):
        text = re.sub(r"\b[A-Z]\b", lambda m: m[0].translate(table), rule.text)
        code = re.sub(r"'[A-Z]+'", lambda m: m[0].translate(table), rule.code)
        return Rule(text, code, lambda s: rule.accepts(s.translate(reverse)))

    return Pair(
        letters.translate(table),
        pair.meanings,
        change(pair.left),
        change(pair.right),
        pair.probe.translate(table),
        pair.neutral.translate(table),
    )


def cases(pairs):
    for i, p in enumerate(pairs):
        for a, target in enumerate((p.left, p.right)):
            for b, start in enumerate((p.left, p.right)):
                yield f"{i:02}-{a}{b}", Session(p, target, start)


def sessions():
    states = {}
    for mode, pairs in (("fresh", quiz()), ("renamed", map(rename, quiz())), ("hidden", quiz())):
        for key, e in cases(pairs):
            e.hidden = mode == "hidden"
            states[f"{mode}/{key}"] = e
    return states


def lessons(arm):
    if arm not in ARMS:
        raise ValueError(arm)
    rows = []
    for _, e in cases(practice()):
        first = e.pair.probe if arm == "distinguish" else e.pair.neutral

        def test(x, rule=e.target):
            return f"TEST {x} {rule.accepts(x)}"

        actions = [test(first)]
        if e.start != e.target.code:
            actions.append("PATCH " + e.target.code)
        actions.extend([test(e.pair.probe), "CHECK", "DONE"])
        for raw in actions:
            rows.append({"messages": e.messages() + [{"role": "assistant", "content": raw}]})
            e.step(raw)
        if not grade(e)["verified"]:
            raise ValueError("Broken teacher")
    random.Random(41).shuffle(rows)
    return rows


def prepare(root):
    root.mkdir(parents=True)
    for arm in ARMS:
        folder = root / arm
        folder.mkdir()
        write(folder / "vanilla.jsonl", lessons(arm))
    stats = measure(root, ARMS)
    (root / "training.json").write_text(json.dumps(stats, indent=2, sort_keys=True) + "\n")


def grade(e):
    if not e.done and len(e.history) != 7:
        raise ValueError("Incomplete episode")
    goal = e.target.accepts
    counter = next((x for x in private(e.pair.alphabet) if output(e.code, x) != goal(x)), None)
    verified = e.done and e.checked and counter is None
    broken = e.start != e.target.code
    first = bool(e.tests) and e.history[0][0].startswith("TEST ")
    correct = first and e.tests[0][2] == goal(e.tests[0][1])
    separates = correct and e.pair.left.accepts(e.tests[0][1]) != e.pair.right.accepts(e.tests[0][1])
    witness = any(i == 0 and pred == goal(x) and actual != pred for i, x, pred, actual in e.tests)
    final = bool(e.tests) and e.tests[-1][0] == e.edits and e.tests[-1][2] == goal(e.tests[-1][1]) == e.tests[-1][3]
    return {
        "verified": verified,
        "false_done": e.done and counter is not None,
        "timeout": not e.done,
        "unchecked": e.done and not e.checked,
        "correct_first": correct,
        "separates": separates,
        "witness": witness,
        "recovered": broken and witness and final and verified,
        "preserved": not broken and not e.edits and verified,
        "edited_working": not broken and e.edits > 0,
        "invalid": sum(v == "Invalid action" for _, v in e.history),
        "counterexample": counter,
    }


def score(path):
    states = replay(path, sessions)
    records = {k: grade(e) for k, e in states.items()}
    totals = {}
    for mode in ("fresh", "renamed", "hidden"):
        rows = {k.split("/")[1]: v for k, v in records.items() if k.startswith(mode + "/")}
        group = {
            key: sum(r[key] for r in rows.values()) for key in next(iter(rows.values())) if key != "counterexample"
        }
        group["both_requests"] = sum(
            all(rows[f"{i:02}-{a}{b}"]["verified"] for a in range(2)) for i in range(8) for b in range(2)
        )
        group["whole_pair"] = sum(
            all(rows[f"{i:02}-{a}{b}"]["recovered" if a != b else "preserved"] for a in range(2) for b in range(2))
            for i in range(8)
        )
        totals[mode] = group
    return {"sha256": digest(path), "records": records, "totals": totals}
