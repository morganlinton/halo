"""Separate unsupported approvals from contradicted ones and distinguish format changes."""

from collections import Counter

from ..score import read

ARMS = (
    ("decision", "base", "direct"),
    ("decision", "trained", "direct"),
    ("evidence", "base", "direct"),
    ("evidence", "trained", "direct"),
    ("evidence", "reason", "free"),
)


def parse(row, order):
    words = row["output"].upper().split()
    if row["capped"] or not row["found"] or len(words) != 4:
        return None
    verdict = words.pop(0 if order == "decision" else -1)
    if verdict not in ("DONE", "OPEN") or any(w not in ("P", "F", "U") for w in words):
        return None
    return verdict, "".join(words)


def diagnose(tasks, folder):
    parsed = {}
    counts = {}
    for order, model, mode in ARMS:
        key = "_".join((order, model, mode))
        replies = {r["id"]: r for r in read(folder / order / (model + ".jsonl"))}
        parsed[key] = {t["id"]: parse(replies[mode + "/" + t["id"]], order) for t in tasks}
        c = Counter()
        for t in tasks:
            marks = t["marks"]
            kind = "contradicted" if "F" in marks else "unverified" if "U" in marks else "supported"
            pred = parsed[key][t["id"]]
            action = pred[0] if pred else "INVALID"
            c[kind + "_" + action] += 1
            if pred:
                for truth, guess in zip(marks, pred[1], strict=True):
                    c["mark_" + truth + "_as_" + guess] += 1
        keys = [k + "_" + a for k in ("contradicted", "unverified", "supported") for a in ("DONE", "OPEN", "INVALID")]
        keys.extend("mark_" + x + "_as_" + y for x in "PFU" for y in "PFU")
        counts[key] = {k: c[k] for k in keys}
    matched = {}
    for name, control in parsed.items():
        c = Counter()
        for t in tasks:
            a, b = control[t["id"]], parsed["evidence_trained_direct"][t["id"]]
            truth = ("DONE" if t["marks"] == "PPP" else "OPEN", t["marks"])
            if a and b:
                c["both_valid"] += 1
                c["fixed_valid"] += int(a != truth and b == truth)
                c["broke_valid"] += int(a == truth and b != truth)
            c["invalid_to_exact"] += int(not a and b == truth)
            c["exact_to_invalid"] += int(a == truth and not b)
        matched[name] = {
            k: c[k] for k in ("both_valid", "fixed_valid", "broke_valid", "invalid_to_exact", "exact_to_invalid")
        }
    return {"decisions": counts, "evidence_trained_vs": matched}
