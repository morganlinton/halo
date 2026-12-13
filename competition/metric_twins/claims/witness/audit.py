"""Retrospective checks on frozen replies. Ground truth enters only after routing."""

import json
import sys
from pathlib import Path

from .consistency import check
from .data import build
from .route import relaxed
from .score import parse, read, score
from .transfer import quiz


def decision(assertion, first):
    values = parse(first)
    if not values:
        return "invalid"
    if values[-1] != "CAUGHT":
        return "negative"
    try:
        result = check(assertion, *values)
    except ValueError:
        return "unsupported"
    return "keep" if result["consistent"] else "conflict"


def panel(folder, tasks):
    models = {name: read(folder / (name + ".jsonl")) for name in ("base", "trained")}
    assertions = {t["id"]: t["messages"][0]["content"].splitlines()[-1] for t in tasks}
    truth = {t["id"]: t for t in tasks}
    out = {}
    for reader, normalize in [("strict", dict), ("last", relaxed)]:
        fallback = {r["id"].split("/")[1]: normalize(r) for r in models["base"] if r["id"].startswith("free/")}
        out[reader] = {}
        for model, rows in models.items():
            routed = []
            checks = {}
            for raw in rows:
                if not raw["id"].startswith("direct/"):
                    continue
                first = normalize(raw)
                key = first["id"].split("/")[1]
                action = decision(assertions[key], first)
                checks[key] = action
                if action == "keep":
                    routed.append(first)
                else:
                    second = fallback[key]
                    routed.append({**second, "id": first["id"], "tokens": first["tokens"] + second["tokens"]})
            out[reader][model] = {
                **score(tasks, routed, "direct"),
                "actions": checks,
                "retried": sum(v != "keep" for v in checks.values()),
                "flagged_weak": sorted(
                    k for k, v in checks.items() if v == "conflict" and truth[k]["label"] == "MISSED"
                ),
                "flagged_good": sorted(
                    k for k, v in checks.items() if v == "conflict" and truth[k]["label"] == "CAUGHT"
                ),
            }
    return out


def report(root):
    return {"first": panel(root / "results", build(False)), "transfer": panel(root / "transfer_results", quiz())}


if __name__ == "__main__":
    sys.stdout.write(json.dumps(report(Path(__file__).parent), indent=2, sort_keys=True) + "\n")
