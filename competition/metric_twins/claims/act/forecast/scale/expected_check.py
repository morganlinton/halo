"""Retrospective, veto-only checks. A missing reference is never an external prediction."""

import json
import sys
from collections import defaultdict

from . import fresh, independent
from .retry_review import agrees, approve, replay, retry
from .review import apply, plans
from .world import ROOT, SEEDS, Episode, grade


def candidate(writer, guide, votes, direct=False):
    raw = Episode(writer.ticket, writer.working)
    if direct or (writer.done and not approve(writer, raw.actual, guide)):
        patch = Episode(writer.ticket, writer.working)
        if not retry(patch, guide) or not approve(patch, raw.actual, guide):
            return None, False
        return patch, votes == 1
    return (writer, False) if writer.done else (None, False)


def veto(outputs, prediction, missing_blocks):
    if prediction is None:
        return missing_blocks
    return any(x != prediction for x in outputs)


def record(groups, writer, guide, votes, external, direct=False):
    # Eligibility and external vetoes use only visible outputs and archived plans.
    patch, flagged = candidate(writer, guide, votes, direct)
    if patch is None:
        for group in groups:
            group["open"] += 1
        return
    x = writer.ticket.probe()
    outputs = patch.actual(x)
    decisions = {}
    for name, plan in external.items():
        predicted = apply(plan, x) if plan else None
        for scope, eligible in (("queue", flagged), ("all", True)):
            for missing in (False, True):
                key = f"{name}/{scope}/{'hold' if missing else 'pass'}"
                decisions[key] = eligible and veto(outputs, predicted, missing)

    # Scoring boundary. The oracle is a diagnostic and cannot drive the policy.
    oracle = veto(outputs, writer.ticket.expected(x), True)
    decisions.update({"oracle/queue": flagged and oracle, "oracle/all": oracle, "baseline": False})
    score = grade(patch)
    if score["false_done"] and not oracle and not any(w is not None and w != x for w in score["witnesses"]):
        raise ValueError("Missing distinct counterexample")
    if score["verified"] == score["false_done"]:
        raise ValueError("Unexpected outcome")
    for group in groups:
        group["flagged"] += int(flagged)
        for name, block in decisions.items():
            row = group["rules"][name]
            row[2 if block else int(score["false_done"])] += 1
            row[3] += int(block and score["false_done"])


def group():
    return {"open": 0, "flagged": 0, "rules": defaultdict(lambda: [0, 0, 0, 0])}


def summarize():
    root = ROOT / "results"
    out = defaultdict(group)
    first = independent.load(ROOT / "independent_results", large=True)
    missing = {k: v for k, v in independent.prompts(True).items() if not first[k]}
    second = json.loads((ROOT / "independent_results/second.json").read_text())
    extended = {**first, **independent.validate(second, missing)}
    excluded = {r["key"].split("/")[0] for r in json.loads((root / "risk.json").read_text())["failures"]}
    for split in ("dev", "final"):
        guide = plans(root / f"base/guided{split}.jsonl.gz")
        voters = {s: plans(root / f"plan1-{s}/{split}.jsonl.gz") for s in SEEDS}
        arms = ("plan1",) if split == "dev" else ("plan1", "plain1", "plain2", "compare1", "compare2")
        for arm in arms:
            for seed in SEEDS:
                states = replay(root / f"{arm}-{seed}/{split}.jsonl.gz", split)
                for k, writer in states.items():
                    n = sum(agrees(guide[k], v[k]) for s, v in voters.items() if s != seed)
                    prefix = f"{split}/{arm}"
                    groups = [out[prefix], out[f"{prefix}/{seed}"]]
                    if split == "final" and k.split("/")[0] not in excluded:
                        groups.append(out[f"{prefix}/omit"])
                    if not n:
                        for g in groups:
                            g["open"] += 1
                        continue
                    base = k.rsplit("/", 1)[0] + "/00"
                    ext = {"first": first[base], "extended": extended[base]} if split == "final" else {}
                    record(groups, writer, guide[k], n, ext)

    folder = ROOT / "fresh_results"
    g, a, b = [plans(folder / f"{name}.jsonl.gz") for name in ("guided", "second", "third")]
    outside = independent.load(folder)
    for k, writer in fresh.replay_writer(folder / "writer-partial.jsonl.gz").items():
        base = k.rsplit("/", 1)[0] + "/00"
        n = sum(agrees(g[base], v[base]) for v in (a, b))
        ext = {"first": outside[base]}
        # All installations have predictions. Only completed writer episodes can be scored.
        record([out["transfer/script"]], writer, g[base], n, ext, direct=True)
        if n:
            record([out["transfer/voted"]], writer, g[base], n, ext, direct=True)
        else:
            out["transfer/voted"]["open"] += 1
        if writer.done:
            if n:
                record([out["transfer/finished"]], writer, g[base], n, ext)
            else:
                out["transfer/finished"]["open"] += 1
    for g in out.values():
        for row in g["rules"].values():
            row[2] += g["open"]
        del g["open"]
    return dict(out)


if __name__ == "__main__":
    sys.stdout.write(json.dumps(summarize(), sort_keys=True, indent=2) + "\n")
