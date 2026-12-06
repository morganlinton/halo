"""Replay actions and separate a correct prediction, a checked repair and a justified stop."""

import argparse
import json
import sys
from pathlib import Path

from ..evidence.run import digest
from ..evidence.score import confirm
from ..evidence.world import LIMIT, TOOLS, parse
from .tasks import ARMS, ROOT, SEEDS, sessions


def grade(e, independent):
    s = e.case
    if not s.done and len(e.history) != LIMIT:
        raise ValueError("Incomplete episode")
    x = s.ticket.probe()
    if independent:
        confirm(s, ["", "UnChanged", x, *s.ticket.private()])
    ok = s.solved()
    verified = ok and s.checked and s.done
    correct = e.forecast == s.ticket.expected(x)
    needed = {n for n, a in zip(TOOLS, s.installed, strict=True) if not s.initially_correct(a)}
    edits = set()
    observed = False
    matched = False
    for raw, result in s.history:
        label, action = parse(raw)
        if action.startswith("EDIT "):
            edits.add(action.split()[1])
            observed = matched = False
        elif action == "PROBE":
            observed = not s.blind
            matched = observed and e.forecast is not None and result == f"scan={e.forecast!r}, render={e.forecast!r}"
    # A final probe followed by an explicit all-clear, CHECK and DONE is observable.
    attested = (
        len(s.history) >= 3 and parse(s.history[-3][0])[1] == "PROBE" and parse(s.history[-2][0]) == ("00", "CHECK")
    )
    return {
        "verified": verified,
        "solved": ok,
        "false_done": s.done and not ok,
        "timeout": not s.done,
        "unchecked": s.done and not s.checked,
        "predicted": e.forecast is not None,
        "correct_prediction": correct,
        "targeted": verified and edits == needed,
        "reprobed": verified and observed,
        "supported": verified and correct and matched and attested,
        "wrong_prediction_done": s.done and e.forecast is not None and not correct,
        "invalid": sum(v == "Invalid action" for _, v in s.history),
    }


def summarize(rows, reverse):
    result = {k: sum(r[k] for r in rows.values()) for k in next(iter(rows.values()))}
    groups = {k.split("-")[0] for k in rows}
    result["complete"] = sum(all(rows[g + "-" + ab]["verified"] for ab in ("00", "01", "10", "11")) for g in groups)
    if reverse:
        result["both_targeted"] = sum(
            all(rows[f"{2 * i + d:02}-{ab}"]["targeted"] for d in (0, 1))
            for i in range(len(groups) // 2)
            for ab in ("00", "01", "10", "11")
        )
    return result


def report(path, independent=True, factory=sessions):
    states = factory()
    for line in path.read_text().splitlines():
        r = json.loads(line)
        e = states[r["id"]]
        e.step(r["action"])
        if independent and parse(e.case.history[-1][0])[1] == "PROBE":
            confirm(e.case, [e.case.ticket.probe()])
        if e.history[-1][1] != r["feedback"]:
            raise ValueError("Feedback mismatch")
    rows = {k: grade(e, independent) for k, e in states.items()}
    totals = {
        name: summarize(
            {k.split("/")[1]: r for k, r in rows.items() if k.startswith(name + "/")},
            name in ("reverse", "blind", "simple", "revealing"),
        )
        for name in sorted({k.split("/")[0] for k in states})
    }
    return {"totals": totals, "records": rows}


def main(root, record):
    for name in ["base", *(f"{arm}-{seed}" for seed in SEEDS for arm in ARMS)]:
        p = root / (name + ".jsonl")
        if digest(p) != p.with_suffix(".complete").read_text().strip():
            raise ValueError("Digest mismatch")
        r = report(p)
        dest = p.with_suffix(".json")
        if record and not dest.exists():
            dest.write_text(json.dumps(r, indent=2, sort_keys=True) + "\n")
        if json.loads(dest.read_text()) != r:
            raise ValueError("Scores changed")
        sys.stdout.write(name + " " + json.dumps(r["totals"]) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT / "results")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    main(args.root, args.record)
